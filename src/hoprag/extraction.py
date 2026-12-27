"""Entity and relation extraction via LangChain structured output.

ADR-0001 confines LangChain to this layer. `with_structured_output` binds the
Pydantic schema to the model's JSON mode, which is what the guide means by a
constrained schema -- and the probe showed it matters: a fixed, small enum set
keeps the model from inventing types.

Two things Pydantic cannot do are handled here and in `constraints.py`:
retrying when the model emits unparseable output, and rejecting relations whose
endpoint *types* make no sense.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from langchain_ollama import ChatOllama

from .config import get_settings
from .constraints import filter_relations
from .schema import Chunk, Entity, EntityType, Extraction, Relation, RelationType


def _dedupe(ext: Extraction) -> Extraction:
    """Drop exact duplicates the model emits.

    Observed: `Oliver Reed --ACTED_IN--> Royal Flash` listed twice in one
    chunk. Duplicates inflate the relation count, skew the quality metrics,
    and become duplicate edges in the Phase 4 graph. Entities differing only
    in TYPE are kept -- that is a real ambiguity for Phase 3 to resolve, not
    a duplicate.
    """
    seen_e: set[tuple[str, str]] = set()
    entities: list[Entity] = []
    for e in ext.entities:
        key = (e.name.strip().lower(), e.type.value)
        if key not in seen_e:
            seen_e.add(key)
            entities.append(e)

    seen_r: set[tuple[str, str, str]] = set()
    relations: list[Relation] = []
    for r in ext.relations:
        key = (r.source.strip().lower(), r.type.value, r.target.strip().lower())
        if key not in seen_r:
            seen_r.add(key)
            relations.append(r)
    return Extraction(entities=entities, relations=relations)

from .constraints import relation_signature

ENTITY_TYPES = ", ".join(t.value for t in EntityType)
# Generated from the domain/range table, so the prompt cannot drift from the
# validator. The bake-off showed 15% of dropped relations were simply
# backwards -- naming a relation without showing its direction invites that.
RELATION_SIGNATURES = "\n".join(f"  {relation_signature(r)}" for r in RelationType)

PROMPT = f"""Extract entities and relations from the text.

Entity types (use ONLY these): {ENTITY_TYPES}

Relations (use ONLY these, and follow the arrow direction exactly):
{RELATION_SIGNATURES}

Entity typing:
  - A human name is PERSON even when it contains a place, a title, or a
    particle: "Otto von Bismarck", "Lola Montez", "Duke of Lauenburg" are all
    PERSON, NOT LOCATION.
  - LOCATION is a place: a city, country, region or building.
  - A school, band, company, army or government body is ORGANIZATION.
  - A film, book, album, song or article is WORK.

Common mistakes to avoid:
  - MEMBER_OF is ONLY for actual membership in an organisation. A person who
    collaborates with, performs for, is chaplain TO, or is a guest of an
    organisation is NOT a member. A division is not a MEMBER_OF its parent.
  - CREATED is the author, composer, writer or director who made the work.
    A record label, publisher, studio or distributor that merely released it
    did NOT create it.
  - BORN_IN takes a place name (a city, region or country), never a
    nationality word. "German" and "English" are NATIONALITY, not BORN_IN.
  - If an entity is the SAME thing under another name ("X, formerly known as
    Y"), do not relate X to Y at all.

Rules:
1. Direction matters. Write `Ed Wood --DIRECTED_BY--> Tim Burton`, NOT
   `Tim Burton --DIRECTED_BY--> Ed Wood`. The arrow above shows which entity
   type goes on each side.
2. EVERY name used in a relation MUST also appear in your entity list, spelled
   identically. If you write a relation ending in "1975", you must also list
   "1975" as a DATE entity.
3. Years and dates are DATE entities. List them before using them.
4. Extract only what the text explicitly states. Do not infer.
5. If the text states no relations, return an empty relation list.

Example:
  Text: "Ed Wood is a 1994 film directed by Tim Burton, starring Johnny Depp.
         Otto von Bismarck was born in Schonhausen."
  entities: Ed Wood (WORK), 1994 (DATE), Tim Burton (PERSON), Johnny Depp (PERSON),
            Otto von Bismarck (PERSON), Schonhausen (LOCATION)
  relations: Ed Wood --DIRECTED_BY--> Tim Burton
             Ed Wood --RELEASED_IN--> 1994
             Johnny Depp --ACTED_IN--> Ed Wood
             Otto von Bismarck --BORN_IN--> Schonhausen

  Note "Otto von Bismarck" is PERSON, not LOCATION, despite looking place-like.

Text:
{{text}}"""


@dataclass
class ExtractionResult:
    chunk_id: str
    title: str
    extraction: Extraction | None
    attempts: int
    elapsed_s: float
    dropped: list[tuple[str, str, str, str]] = field(default_factory=list)
    repaired: int = 0
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.extraction is not None

    def to_record(self) -> dict:
        """JSONL row. Raw model output is preserved rather than normalised, so
        Phases 3 and 4 can be re-run without paying the extraction cost again."""
        return {
            "chunk_id": self.chunk_id,
            "title": self.title,
            "ok": self.ok,
            "attempts": self.attempts,
            "elapsed_s": round(self.elapsed_s, 2),
            "error": self.error,
            "entities": [e.model_dump(mode="json") for e in self.extraction.entities]
            if self.extraction else [],
            "relations": [r.model_dump(mode="json") for r in self.extraction.relations]
            if self.extraction else [],
            "dropped": self.dropped,
            "repaired": self.repaired,
        }


def get_extractor(model: str | None = None, reasoning: bool | None = None):
    s = get_settings()
    llm = ChatOllama(
        model=model or s.extraction_model,
        base_url=s.ollama_base_url,
        temperature=0.0,
        seed=s.random_seed,
        reasoning=s.ollama_reasoning if reasoning is None else reasoning,
        # Bounded output is not an optimisation, it is a correctness
        # requirement for a batch job: see config.extraction_num_predict.
        num_predict=s.extraction_num_predict,
        num_ctx=s.extraction_num_ctx,
        keep_alive="30m",  # avoid reloading 5GB of weights between chunks
    )
    return llm.with_structured_output(Extraction)


def extract_chunk(
    chunk: Chunk,
    extractor=None,
    max_attempts: int = 3,
    max_chars: int = 1200,
) -> ExtractionResult:
    """Extract from one chunk, retrying on unparseable output.

    Retries exist because structured output can fail transiently -- a truncated
    or malformed JSON object raises rather than returning something wrong. The
    attempt count is recorded so the retry rate is visible in the results: a
    rising retry rate is the early signal that a model cannot hold the schema,
    and it multiplies run time long before it breaks correctness.
    """
    extractor = extractor or get_extractor()
    started = time.perf_counter()
    last_error = None

    for attempt in range(1, max_attempts + 1):
        try:
            out = _dedupe(extractor.invoke(PROMPT.format(text=chunk.text[:max_chars])))
            kept, dropped, repaired = filter_relations(out.relations, out.entities)
            kept = _dedupe(Extraction(entities=out.entities, relations=kept)).relations
            return ExtractionResult(
                chunk_id=chunk.chunk_id,
                title=chunk.title,
                extraction=Extraction(entities=out.entities, relations=kept),
                attempts=attempt,
                elapsed_s=time.perf_counter() - started,
                dropped=[(r.source, r.type.value, r.target, why) for r, why in dropped],
                repaired=repaired,
            )
        except Exception as exc:  # noqa: BLE001 - any failure is a retry
            last_error = f"{type(exc).__name__}: {exc}"[:200]

    return ExtractionResult(
        chunk_id=chunk.chunk_id,
        title=chunk.title,
        extraction=None,
        attempts=max_attempts,
        elapsed_s=time.perf_counter() - started,
        error=last_error,
    )

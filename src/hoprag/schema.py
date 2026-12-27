"""Fixed extraction schema.

The guide is explicit that a *constrained* schema gives a much cleaner graph
than free-form extraction, and that letting the LLM invent entity and relation
types is a common mistake. So the type sets below are closed enums, kept small
on purpose. Phase 2 feeds these to LangChain's with_structured_output().

Widening these enums is a deliberate decision, not a convenience -- every new
type fragments the graph and makes traversal less likely to connect anything.
"""

from enum import StrEnum

from pydantic import BaseModel, Field


class EntityType(StrEnum):
    PERSON = "PERSON"
    ORGANIZATION = "ORGANIZATION"
    LOCATION = "LOCATION"
    WORK = "WORK"          # film, book, album, article
    EVENT = "EVENT"
    DATE = "DATE"


class RelationType(StrEnum):
    DIRECTED_BY = "DIRECTED_BY"
    CREATED = "CREATED"        # wrote / produced / composed
    BORN_IN = "BORN_IN"
    DIED_IN = "DIED_IN"
    LOCATED_IN = "LOCATED_IN"
    MEMBER_OF = "MEMBER_OF"
    FOUNDED_BY = "FOUNDED_BY"
    # SPOUSE_OF removed 2026-12-27: judged 5/5 wrong on the 30-chunk sample.
    # The model used it for collaborators ("Bertolt Brecht SPOUSE_OF Kurt
    # Weill"), and marriage is almost never the bridge in a HotpotQA question.
    # A relation that is always wrong is worse than a missing one: it produces
    # confident false edges that traversal will happily follow.
    # PART_OF removed 2026-12-27: judged 18/22 wrong (82%) on the 30-chunk
    # sample. After MEMBER_OF was tightened the model moved the same junk here
    # ("German Empire PART_OF Europe"), confirming it was functioning as a
    # catch-all rather than a relation. Removing it moved precision 68.6% ->
    # 82.5%. Cost: episode-of-series and company-subsidiary edges are no
    # longer expressible. That is 2 true edges lost against 18 false ones.
    RELEASED_IN = "RELEASED_IN"
    # Added 2026-12-26 after measurement, not speculation. The probe showed
    # qwen3:8b emitting `PERSON BORN_IN <a date>` because the schema offered
    # no way to express a birth date. Giving the model the correct slot is a
    # better fix than filtering the symptom.
    BORN_ON = "BORN_ON"
    DIED_ON = "DIED_ON"
    # Added 2026-12-26 from the Phase 2 bake-off drop data, not from guesswork.
    # 44% of qwen3:8b's dropped relations were the model reaching for a slot
    # the schema did not have: PART_OF was the dump bucket for "actor in film"
    # (24 drops), and people were given LOCATED_IN for places they were merely
    # from. Four precise relations rather than one vague ASSOCIATED_WITH, so
    # every edge in the Phase 4 graph still means something specific.
    ACTED_IN = "ACTED_IN"
    BASED_ON = "BASED_ON"
    NATIONALITY = "NATIONALITY"
    AFFILIATED_WITH = "AFFILIATED_WITH"


class Entity(BaseModel):
    name: str = Field(description="Surface name exactly as written in the text")
    type: EntityType


class Relation(BaseModel):
    source: str = Field(description="Name of the source entity")
    type: RelationType
    target: str = Field(description="Name of the target entity")


class Extraction(BaseModel):
    """What the LLM returns for a single chunk."""

    entities: list[Entity] = Field(default_factory=list)
    relations: list[Relation] = Field(default_factory=list)


class Chunk(BaseModel):
    """A retrievable unit of text.

    chunk_id is carried through extraction, the graph, retrieval and the final
    answer so every claim can cite its source text. The guide calls this out,
    and it is also what makes supporting-fact recall measurable at all.
    """

    chunk_id: str
    text: str
    title: str
    # Character spans of the original HotpotQA sentences within `text`.
    # Supporting facts are labelled (title, sent_id), so keeping offsets means
    # sentence-level recall stays computable later without re-ingesting.
    sentence_offsets: list[tuple[int, int]] = Field(default_factory=list)

    def sentence(self, sent_id: int) -> str | None:
        if 0 <= sent_id < len(self.sentence_offsets):
            start, end = self.sentence_offsets[sent_id]
            return self.text[start:end]
        return None

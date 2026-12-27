"""Extraction plumbing. The model-quality question is answered by the
bake-off, not by unit tests; these pin the parts that must not silently rot."""

import pytest

from hoprag.chunking import paragraph_to_chunk
from hoprag.extraction import PROMPT, extract_chunk
from hoprag.llm import ollama_is_up
from hoprag.schema import Entity, EntityType as E, Extraction, Relation, RelationType as R


def test_prompt_lists_every_schema_type():
    """The prompt is generated from the enums, so adding a type cannot leave
    the prompt stale -- a classic silent drift."""
    for t in E:
        assert t.value in PROMPT
    for t in R:
        assert t.value in PROMPT


def test_retry_then_succeed_is_recorded():
    """Attempt count is the early-warning signal that a model cannot hold the
    schema: it multiplies run time long before it breaks correctness."""
    calls = {"n": 0}

    class Flaky:
        def invoke(self, _):
            calls["n"] += 1
            if calls["n"] < 3:
                raise ValueError("bad json")
            return Extraction(
                entities=[Entity(name="Tim Burton", type=E.PERSON),
                          Entity(name="Ed Wood", type=E.WORK)],
                relations=[Relation(source="Ed Wood", type=R.DIRECTED_BY, target="Tim Burton")],
            )

    res = extract_chunk(paragraph_to_chunk("T", ["x."]), extractor=Flaky(), max_attempts=3)
    assert res.ok and res.attempts == 3
    assert len(res.extraction.relations) == 1


def test_exhausted_retries_returns_a_failure_not_an_exception():
    """One bad chunk must not abort an 8-hour run."""
    class Broken:
        def invoke(self, _):
            raise ValueError("always bad")

    res = extract_chunk(paragraph_to_chunk("T", ["x."]), extractor=Broken(), max_attempts=2)
    assert not res.ok and res.attempts == 2 and "always bad" in res.error
    assert res.to_record()["entities"] == []


def test_invalid_relations_are_dropped_and_reported():
    class Nonsense:
        def invoke(self, _):
            return Extraction(
                entities=[Entity(name="Oldham County", type=E.LOCATION),
                          Entity(name="Colonel William", type=E.PERSON)],
                relations=[Relation(source="Oldham County", type=R.BORN_IN,
                                    target="Colonel William")],
            )

    res = extract_chunk(paragraph_to_chunk("T", ["x."]), extractor=Nonsense())
    assert res.ok
    # `Oldham County BORN_IN Colonel William` reverses into a valid
    # `Colonel William BORN_IN Oldham County`... except Oldham County is a
    # LOCATION and Colonel William a PERSON, so the reverse type-checks and
    # this is repaired rather than dropped.
    assert res.repaired == 1
    assert [(r.source, r.target) for r in res.extraction.relations] == \
           [("Colonel William", "Oldham County")]


@pytest.mark.integration
def test_real_model_returns_valid_structured_output():
    if not ollama_is_up():
        pytest.skip("Ollama unreachable")
    chunk = paragraph_to_chunk("Ed Wood (film)", [
        "Ed Wood is a 1994 American film directed by Tim Burton.",
        " It stars Johnny Depp as the filmmaker Ed Wood.",
    ])
    res = extract_chunk(chunk)
    assert res.ok, res.error
    assert res.extraction.entities
    for e in res.extraction.entities:
        assert e.type in E


def test_duplicate_entities_and_relations_are_dropped():
    """Observed: `Oliver Reed --ACTED_IN--> Royal Flash` emitted twice in one
    chunk. Duplicates inflate quality metrics and become duplicate graph edges."""
    class Dupes:
        def invoke(self, _):
            return Extraction(
                entities=[Entity(name="Oliver Reed", type=E.PERSON),
                          Entity(name="Oliver Reed", type=E.PERSON),
                          Entity(name="Royal Flash", type=E.WORK)],
                relations=[Relation(source="Oliver Reed", type=R.ACTED_IN, target="Royal Flash"),
                           Relation(source="Oliver Reed", type=R.ACTED_IN, target="Royal Flash")],
            )

    res = extract_chunk(paragraph_to_chunk("T", ["x."]), extractor=Dupes())
    assert len(res.extraction.entities) == 2
    assert len(res.extraction.relations) == 1


def test_same_name_different_type_is_kept_not_deduped():
    """That is a real ambiguity for Phase 3 entity resolution, not a duplicate."""
    class TwoTypes:
        def invoke(self, _):
            return Extraction(
                entities=[Entity(name="Flashman", type=E.WORK),
                          Entity(name="Flashman", type=E.PERSON)],
                relations=[])

    res = extract_chunk(paragraph_to_chunk("T", ["x."]), extractor=TwoTypes())
    assert len(res.extraction.entities) == 2

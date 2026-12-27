"""Entity resolution.

Every case here is a real pair observed in the corpus, not an invented one.
The MUST-NOT-MERGE cases matter more than the should-merge ones: a false merge
fuses two entities into one node, and every traversal through it produces a
confident wrong path. A missed merge only fails to help.
"""

import pytest

from hoprag.resolution import (ROLE_NOISE, blocking_key, decide, name_tokens,
                               normalize_name, resolve, surname)
from hoprag.schema import EntityType as E

SHOULD_MERGE = [
    ("bing crosby", "harry lillis bing crosby jr", E.PERSON),
    ("george mikan", "george lawrence mikan jr", E.PERSON),
    ("johnny mcdaid", "john johnny mcdaid", E.PERSON),
    ("keith park", "Air Chief Marshal Keith Rodney Park", E.PERSON),
    ("musschenbroek", "pieter van musschenbroek", E.PERSON),
    ("morgan earp", "morgan seth earp", E.PERSON),
    ("King George III", "George III", E.PERSON),
    ("sinclair oil corp", "sinclair oil corporation", E.ORGANIZATION),
    ("university of missouri", "univ of missouri", E.ORGANIZATION),
]

MUST_NOT_MERGE = [
    # The subset trap: token_set_ratio scores every one of these 100.
    ("ipswich", "ipswich town", E.LOCATION),
    ("tenerife", "tenerife airport disaster", E.LOCATION),
    ("american", "american power boat association", E.LOCATION),
    ("godiva", "godiva chocolatier", E.ORGANIZATION),
    # Surname collisions between unrelated people.
    ("King James I", "Kevin James", E.PERSON),
    ("King James I", "LeBron James", E.PERSON),
    ("King George III", "Prince George", E.PERSON),
    ("john smith", "john brown", E.PERSON),
    # Numbers and numerals distinguish.
    ("Interstate 35", "Interstate 75", E.LOCATION),
    ("Gasherbrum I", "Gasherbrum III", E.LOCATION),
    ("George III", "George IV", E.PERSON),
    ("february 2 2013", "february 2002", E.DATE),
    ("Progress M-15", "Progress M-17", E.WORK),
    # Occupational words must not justify a merge.
    ("Assistant Town Marshal Morgan Earp",
     "Deputy U.S. Marshal Tombstone Town Marshal Virgil Earp", E.PERSON),
]


@pytest.mark.parametrize("a,b,t", SHOULD_MERGE)
def test_should_merge(a, b, t):
    d = decide(a, b, t)
    assert d.merge, f"{a!r} ~ {b!r} rejected as {d.rule}"


@pytest.mark.parametrize("a,b,t", MUST_NOT_MERGE)
def test_must_not_merge(a, b, t):
    d = decide(a, b, t)
    assert not d.merge, f"{a!r} ~ {b!r} wrongly merged by {d.rule}"


def test_merge_is_symmetric():
    """Order must not change the outcome, or results depend on iteration order."""
    for a, b, t in SHOULD_MERGE + MUST_NOT_MERGE:
        assert decide(a, b, t).merge == decide(b, a, t).merge, (a, b)


def test_dates_only_merge_exactly():
    assert decide("1975", "1975", E.DATE).merge
    assert not decide("1975", "1976", E.DATE).merge


def test_normalisation_basics():
    assert normalize_name("Ed Wood (film)") == "ed wood"
    assert normalize_name("Beyoncé") == "beyonce"
    assert normalize_name("Sinclair Oil Corp.") == "sinclair oil corporation"


def test_initials_are_not_expanded():
    """`s` once expanded to `south`, turning "U.S." into "u south"."""
    assert "south" not in normalize_name("Deputy U.S. Marshal")


def test_surname_ignores_honorifics_and_regnal_numbers():
    assert surname("Air Chief Marshal Keith Rodney Park") == "park"
    assert surname("King George III") == "george"


def test_role_words_are_registered_noise():
    assert {"town", "marshal", "deputy"} <= ROLE_NOISE


def test_blocking_never_hides_a_valid_merge():
    """Every pair we intend to merge must share a block, or it is never
    compared and the rule is dead code."""
    for a, b, t in SHOULD_MERGE:
        assert blocking_key(a, t) == blocking_key(b, t), (a, b)


def test_transitive_clustering():
    mentions = [("Bing Crosby", E.PERSON, "c1"),
                ("Harry Lillis Bing Crosby Jr", E.PERSON, "c2"),
                ("Ipswich", E.LOCATION, "c1"),
                ("Ipswich Town", E.LOCATION, "c3")]
    clusters = resolve(mentions)
    sizes = sorted(len(c.members) for c in clusters.values())
    assert sizes == [1, 1, 2]


def test_generic_entities_are_flagged_not_deleted():
    """Generic nodes create false bridges, but deleting them would destroy
    real relations, so the flag is advisory."""
    mentions = [("American", E.LOCATION, f"c{i}") for i in range(30)]
    clusters = resolve(mentions, generic_doc_freq=25)
    c = next(iter(clusters.values()))
    assert c.generic and len(c.chunk_ids) == 30


def test_resolution_output_records_its_source(tmp_path, monkeypatch):
    """A resolution artifact must name the extraction it came from.

    This artifact was once generated while a retry pass was still appending
    chunks, so it silently described an older corpus. Phase 1 had the same
    class of failure -- two eval runs disagreed and nothing recorded which
    corpus each saw. A stale artifact should announce itself.
    """
    import json
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import resolve_entities as re_mod

    src = tmp_path / "extractions.jsonl"
    src.write_text(json.dumps({
        "chunk_id": "c1", "title": "T", "ok": True,
        "entities": [{"name": "Bing Crosby", "type": "PERSON"}], "relations": [],
    }) + "\n")
    monkeypatch.setattr(re_mod, "EXTRACTIONS", src)

    fp = re_mod.extraction_fingerprint()
    assert fp["rows"] == 1 and fp["ok_rows"] == 1 and len(fp["sha"]) == 16

    # Any change to the extraction must change the fingerprint.
    src.write_text(src.read_text() + json.dumps({
        "chunk_id": "c2", "title": "U", "ok": True,
        "entities": [{"name": "Tim Burton", "type": "PERSON"}], "relations": [],
    }) + "\n")
    assert re_mod.extraction_fingerprint()["sha"] != fp["sha"]

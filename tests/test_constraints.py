"""Domain/range validation.

These cases are the actual failures observed from qwen3:8b during the Phase 2
probe, not invented ones. Pydantic accepts all of them -- `type` is a valid
enum member in every case -- which is precisely why this layer exists.
"""

import pytest

from hoprag.constraints import DOMAIN_RANGE, check, filter_relations, repair_direction
from hoprag.schema import Entity, EntityType as E, Relation, RelationType as R

ENTS = [
    Entity(name="Oldham County", type=E.LOCATION),
    Entity(name="Colonel William", type=E.PERSON),
    Entity(name="Kentucky", type=E.LOCATION),
    Entity(name="17 December 1738", type=E.DATE),
    Entity(name="Ed Wood", type=E.WORK),
    Entity(name="Tim Burton", type=E.PERSON),
]


def rel(s, t, tgt):
    return Relation(source=s, type=t, target=tgt)


def test_every_relation_type_has_a_constraint():
    """A new RelationType with no entry would raise KeyError at extraction
    time, deep inside an 8-hour run. Catch it here instead."""
    assert set(DOMAIN_RANGE) == set(R)


@pytest.mark.parametrize("r", [
    rel("Colonel William", R.BORN_IN, "Kentucky"),
    rel("Colonel William", R.BORN_ON, "17 December 1738"),
    rel("Oldham County", R.LOCATED_IN, "Kentucky"),
    rel("Ed Wood", R.DIRECTED_BY, "Tim Burton"),
])
def test_valid_relations_pass(r):
    assert check(r, ENTS) is None


def test_location_cannot_be_born():
    """Observed: `Oldham County BORN_IN Colonel William`."""
    assert "source is LOCATION" in check(rel("Oldham County", R.BORN_IN, "Colonel William"), ENTS)


def test_born_in_rejects_a_date():
    """Observed: `Col. John BORN_IN 17 December 1738`. The fix was to add
    BORN_ON rather than to accept this."""
    assert "target is DATE" in check(rel("Colonel William", R.BORN_IN, "17 December 1738"), ENTS)


def test_relation_endpoints_must_be_in_the_entity_list():
    """A dangling endpoint cannot become a graph edge: there is no node."""
    assert check(rel("Nobody", R.BORN_IN, "Kentucky"), ENTS) == "source not in entity list"
    assert check(rel("Colonel William", R.BORN_IN, "Nowhere"), ENTS) == "target not in entity list"


def test_self_loops_rejected():
    assert check(rel("Kentucky", R.LOCATED_IN, "Kentucky"), ENTS) == "self-loop"


def test_endpoint_matching_is_case_insensitive():
    """The model is inconsistent about casing between its entity list and its
    relation endpoints; dropping a good relation over that would understate
    extraction quality."""
    assert check(rel("colonel william", R.BORN_IN, "KENTUCKY"), ENTS) is None


def test_filter_splits_explains_and_counts_repairs():
    kept, dropped, repaired = filter_relations([
        rel("Colonel William", R.BORN_IN, "Kentucky"),      # valid
        rel("Oldham County", R.BORN_IN, "Colonel William"), # backwards -> repaired
        rel("Kentucky", R.DIRECTED_BY, "Oldham County"),    # nonsense both ways
    ], ENTS)
    assert len(kept) == 2 and repaired == 1 and len(dropped) == 1


def test_backwards_relation_is_repaired_not_dropped():
    """The bake-off showed ~15% of drops were the model picking the right pair
    and the right relation, then writing the arguments the wrong way round."""
    fixed = repair_direction(rel("Tim Burton", R.DIRECTED_BY, "Ed Wood"),
                             ENTS + [Entity(name="Ed Wood", type=E.WORK)])
    assert fixed is not None
    assert (fixed.source, fixed.target) == ("Ed Wood", "Tim Burton")


def test_repair_declines_when_reverse_is_also_invalid():
    """Repair must never invent an edge. If neither direction type-checks,
    there is nothing unambiguous to do and the relation is dropped."""
    assert repair_direction(rel("Kentucky", R.DIRECTED_BY, "Oldham County"), ENTS) is None


def test_repair_is_a_noop_on_already_valid_relations():
    assert repair_direction(rel("Colonel William", R.BORN_IN, "Kentucky"), ENTS) is None


def test_a_name_with_two_types_is_valid_under_either():
    """"Flashman" is both a novel (WORK) and its protagonist (PERSON), and the
    model lists both. Resolving to only one reading made a valid
    `Royal Flash --BASED_ON--> Flashman` fail."""
    ents = [Entity(name="Royal Flash", type=E.WORK),
            Entity(name="Flashman", type=E.WORK),
            Entity(name="Flashman", type=E.PERSON)]
    assert check(rel("Royal Flash", R.BASED_ON, "Flashman"), ents) is None
    assert check(rel("Flashman", R.ACTED_IN, "Royal Flash"), ents) is None


def test_multi_type_error_message_lists_all_readings():
    ents = [Entity(name="X", type=E.DATE), Entity(name="X", type=E.EVENT),
            Entity(name="Y", type=E.PERSON)]
    why = check(rel("X", R.BORN_IN, "Y"), ents)
    assert "DATE/EVENT" in why

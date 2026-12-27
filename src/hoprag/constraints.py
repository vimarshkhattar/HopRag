"""Domain/range constraints on relations.

Pydantic validates that `type` is a member of the enum, but not that the
*combination* makes sense: `Oldham County BORN_IN Colonel William` passes
schema validation while being nonsense. Counties are not born, and people are
not places.

The table below is the semantic layer Pydantic cannot express. Relations that
violate it are dropped, and the drop rate is reported as a quality metric --
a high rate means either the model is weak or the schema does not fit the
corpus, and those need telling apart.
"""

from __future__ import annotations

from .schema import Entity, EntityType as E, Relation, RelationType as R

# relation -> (allowed source types, allowed target types)
DOMAIN_RANGE: dict[R, tuple[frozenset[E], frozenset[E]]] = {
    R.DIRECTED_BY:  (frozenset({E.WORK}),                    frozenset({E.PERSON})),
    R.CREATED:      (frozenset({E.PERSON, E.ORGANIZATION}),  frozenset({E.WORK})),
    R.BORN_IN:      (frozenset({E.PERSON}),                  frozenset({E.LOCATION})),
    R.DIED_IN:      (frozenset({E.PERSON}),                  frozenset({E.LOCATION})),
    R.BORN_ON:      (frozenset({E.PERSON}),                  frozenset({E.DATE})),
    R.DIED_ON:      (frozenset({E.PERSON}),                  frozenset({E.DATE})),
    R.LOCATED_IN:   (frozenset({E.LOCATION, E.ORGANIZATION, E.EVENT}),
                                                             frozenset({E.LOCATION})),
    R.MEMBER_OF:    (frozenset({E.PERSON, E.ORGANIZATION}),  frozenset({E.ORGANIZATION})),
    R.FOUNDED_BY:   (frozenset({E.ORGANIZATION}),            frozenset({E.PERSON})),
    R.RELEASED_IN:  (frozenset({E.WORK, E.EVENT}),           frozenset({E.DATE, E.LOCATION})),
    R.ACTED_IN:     (frozenset({E.PERSON}),                  frozenset({E.WORK})),
    R.BASED_ON:     (frozenset({E.WORK}),                    frozenset({E.WORK})),
    R.NATIONALITY:  (frozenset({E.PERSON}),                  frozenset({E.LOCATION})),
    R.AFFILIATED_WITH: (frozenset({E.PERSON}),               frozenset({E.ORGANIZATION})),
}


def relation_signature(rel: R) -> str:
    """`SOURCE|SOURCE --REL--> TARGET` -- the prompt is built from this.

    Generating the prompt's relation list from the same table the validator
    uses means the two cannot drift apart. The bake-off showed 15% of dropped
    relations were simply the wrong way round (`PERSON DIRECTED_BY WORK`),
    which is what happens when the prompt names a relation but never shows its
    direction."""
    src, tgt = DOMAIN_RANGE[rel]
    s = "|".join(sorted(t.value for t in src))
    t = "|".join(sorted(t.value for t in tgt))
    return f"{s} --{rel.value}--> {t}"


def _type_index(entities: list[Entity]) -> dict[str, set[E]]:
    """Map each name to the SET of types claimed for it.

    A name legitimately carries two types: "Flashman" is both a novel (WORK)
    and its protagonist (PERSON), and the model lists both. Keeping only the
    last one made `Royal Flash --BASED_ON--> Flashman` fail, because the
    lookup resolved to PERSON when a WORK reading was available and valid.

    Matching is case-insensitive because the model is not consistent about
    casing between its entity list and its relation endpoints, and discarding
    a good relation over capitalisation would understate quality.
    """
    index: dict[str, set[E]] = {}
    for e in entities:
        index.setdefault(e.name.strip().lower(), set()).add(e.type)
    return index


def check(relation: Relation, entities: list[Entity]) -> str | None:
    """Return None if valid, else a short reason the relation was dropped."""
    types = _type_index(entities)
    src = types.get(relation.source.strip().lower())
    tgt = types.get(relation.target.strip().lower())

    if src is None:
        return "source not in entity list"
    if tgt is None:
        return "target not in entity list"
    if relation.source.strip().lower() == relation.target.strip().lower():
        return "self-loop"

    allowed_src, allowed_tgt = DOMAIN_RANGE[relation.type]
    # Valid if ANY declared reading of each endpoint satisfies the constraint.
    if not (src & allowed_src):
        return (f"source is {'/'.join(sorted(s.value for s in src))}, "
                f"expected {'/'.join(sorted(t.value for t in allowed_src))}")
    if not (tgt & allowed_tgt):
        return (f"target is {'/'.join(sorted(s.value for s in tgt))}, "
                f"expected {'/'.join(sorted(t.value for t in allowed_tgt))}")
    return None


def repair_direction(relation: Relation, entities: list[Entity]) -> Relation | None:
    """If a relation is invalid as written but valid reversed, return it reversed.

    The bake-off showed ~15% of dropped relations were simply backwards --
    `Richard Lester --DIRECTED_BY--> Royal Flash` instead of the reverse. The
    model identified the right pair and the right relation, and only got the
    argument order wrong.

    This is safe precisely because the type system makes it unambiguous: we
    repair only when the forward direction fails AND the reverse passes. For a
    symmetric relation (same type on both sides, e.g. PART_OF between two
    WORKs) the forward direction never fails on type grounds, so this never
    fires on one. Returns None when there is nothing unambiguous to do.
    """
    if check(relation, entities) is None:
        return None  # already valid, nothing to repair
    reversed_rel = Relation(
        source=relation.target, type=relation.type, target=relation.source
    )
    if check(reversed_rel, entities) is None:
        return reversed_rel
    return None


def filter_relations(
    relations: list[Relation], entities: list[Entity]
) -> tuple[list[Relation], list[tuple[Relation, str]], int]:
    """Split relations into (kept, [(dropped, reason)], n_repaired).

    Repaired relations are counted separately from cleanly-valid ones so the
    model's raw direction accuracy stays visible. Hiding the repair would make
    a model look better than it is.
    """
    kept: list[Relation] = []
    dropped: list[tuple[Relation, str]] = []
    repaired = 0
    for rel in relations:
        reason = check(rel, entities)
        if reason is None:
            kept.append(rel)
            continue
        fixed = repair_direction(rel, entities)
        if fixed is not None:
            kept.append(fixed)
            repaired += 1
        else:
            dropped.append((rel, reason))
    return kept, dropped, repaired

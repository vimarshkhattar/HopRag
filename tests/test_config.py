"""Unit tests -- no services needed."""

from hoprag.config import Settings
from hoprag.schema import Entity, EntityType, Extraction, Relation, RelationType

import pytest
from pydantic import ValidationError


def test_settings_defaults_are_sane():
    s = Settings(_env_file=None)
    assert s.neo4j_uri.startswith("bolt://")
    assert s.embedding_dim > 0
    assert s.top_k > 0


def test_entity_type_enum_is_closed():
    """The schema must reject invented types -- that is its whole purpose."""
    with pytest.raises(ValidationError):
        Entity(name="Tenet", type="MOVIE")  # not in EntityType


def test_relation_type_enum_is_closed():
    with pytest.raises(ValidationError):
        Relation(source="A", type="SORT_OF_RELATED_TO", target="B")


def test_valid_extraction_round_trips():
    e = Extraction(
        entities=[
            Entity(name="Christopher Nolan", type=EntityType.PERSON),
            Entity(name="Tenet", type=EntityType.WORK),
        ],
        relations=[
            Relation(source="Tenet", type=RelationType.DIRECTED_BY, target="Christopher Nolan")
        ],
    )
    assert Extraction.model_validate_json(e.model_dump_json()) == e


def test_empty_extraction_is_valid():
    """Many chunks legitimately contain no extractable relations."""
    assert Extraction().entities == []

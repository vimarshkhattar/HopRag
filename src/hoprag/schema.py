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
    SPOUSE_OF = "SPOUSE_OF"
    PART_OF = "PART_OF"
    RELEASED_IN = "RELEASED_IN"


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

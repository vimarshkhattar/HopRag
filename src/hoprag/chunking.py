"""Paragraph-level chunking.

One HotpotQA paragraph becomes one chunk. This is a deliberate departure from
the generic "~500 tokens with overlap" advice, because supporting facts are
labelled `(title, sent_id)`: a chunk that maps 1:1 to a title makes

    sf_recall = |retrieved_titles & gold_titles| / |gold_titles|

exactly computable. Arbitrary token windows would straddle titles and turn the
project's headline metric into an approximation.
"""

from __future__ import annotations

import hashlib

from .schema import Chunk


def normalize_title(title: str) -> str:
    """Titles arrive from two fields (`supporting_facts` and `context`) whose
    casing and whitespace are not guaranteed to agree. Normalise once, here."""
    return " ".join(title.split()).strip().lower()


def chunk_id_for(title: str) -> str:
    """Stable across runs and machines.

    A hash of the normalised title, not an enumeration index: ingesting in a
    different order must not renumber chunks, or every stored embedding and
    every eval CSV from a previous run silently refers to the wrong text.
    """
    return hashlib.sha1(normalize_title(title).encode("utf-8")).hexdigest()[:16]


def paragraph_to_chunk(title: str, sentences: list[str]) -> Chunk:
    """Join sentences into one paragraph, recording each sentence's span.

    HotpotQA sentences usually carry their own leading space, so they are
    concatenated verbatim rather than joined on a separator -- that keeps the
    recorded offsets exact against the stored text.
    """
    parts: list[str] = []
    offsets: list[tuple[int, int]] = []
    cursor = 0
    for sent in sentences:
        parts.append(sent)
        offsets.append((cursor, cursor + len(sent)))
        cursor += len(sent)

    return Chunk(
        chunk_id=chunk_id_for(title),
        text="".join(parts),
        title=title.strip(),
        sentence_offsets=offsets,
    )

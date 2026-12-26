from hoprag.chunking import chunk_id_for, normalize_title, paragraph_to_chunk

SENTS = ["Ed Wood is a 1994 film.", " It was directed by Tim Burton.", " It stars Johnny Depp."]


def test_chunk_id_is_stable_and_case_insensitive():
    """Ids must not depend on ingestion order or casing: stored embeddings and
    previously written eval CSVs reference them."""
    assert chunk_id_for("Ed Wood (film)") == chunk_id_for("ed wood (FILM)")
    assert chunk_id_for("Ed Wood (film)") == chunk_id_for("  Ed Wood (film)  ")
    assert chunk_id_for("Ed Wood (film)") != chunk_id_for("Ed Wood")


def test_sentence_offsets_reconstruct_the_text_exactly():
    c = paragraph_to_chunk("Ed Wood (film)", SENTS)
    assert c.text == "".join(SENTS)
    for i, sent in enumerate(SENTS):
        assert c.sentence(i) == sent


def test_sentence_out_of_range_returns_none():
    assert paragraph_to_chunk("T", SENTS).sentence(99) is None


def test_empty_paragraph():
    c = paragraph_to_chunk("Empty", [])
    assert c.text == "" and c.sentence_offsets == []


def test_normalize_title_collapses_whitespace():
    assert normalize_title("  Ed   Wood  ") == "ed wood"

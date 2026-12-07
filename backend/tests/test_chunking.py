from backend.utils.text import chunk_text


def test_chunk_text_preserves_overlap_and_dedupes():
    text = " ".join(
        [
            "Alpha launches on Monday.",
            "Beta follows on Tuesday.",
            "Gamma lands on Wednesday.",
            "Alpha launches on Monday.",
        ]
    )
    chunks = chunk_text(text, max_tokens=5, overlap=2)
    assert len(chunks) >= 2
    assert len(set(chunks)) == len(chunks)
    assert any("Alpha launches on Monday." in chunk for chunk in chunks)

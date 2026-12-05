"""Tests for page-aware text chunking."""

import pytest

from app.services.chunking import split_text


def test_split_text_preserves_page_and_overlap() -> None:
    chunks = split_text("one two three four five six", page=2, size=4, overlap=1)

    assert [chunk.text for chunk in chunks] == [
        "one two three four",
        "four five six",
    ]
    assert all(chunk.page == 2 for chunk in chunks)


def test_empty_text_returns_no_chunks() -> None:
    assert split_text("   ", page=1, size=10, overlap=2) == []


def test_overlap_must_be_smaller_than_chunk_size() -> None:
    with pytest.raises(ValueError):
        split_text("some text", page=1, size=4, overlap=4)

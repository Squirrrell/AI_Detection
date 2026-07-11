from unittest.mock import MagicMock, patch

from app.chunking import split_text_chunks


class _FakeTokenizer:
    def encode(self, text: str, add_special_tokens: bool = False) -> list[int]:
        return list(range(len(text.split())))

    def decode(self, token_ids: list[int], skip_special_tokens: bool = True) -> str:
        return " ".join(f"word{index}" for index in token_ids)


@patch("app.chunking.get_models")
def test_split_text_chunks_short_text(mock_get_models):
    mock_get_models.return_value = MagicMock(binoculars_tokenizer=_FakeTokenizer())
    chunks = split_text_chunks("one two three four")
    assert chunks == ["one two three four"]


@patch("app.chunking.get_models")
def test_split_text_chunks_long_text(mock_get_models):
    mock_get_models.return_value = MagicMock(binoculars_tokenizer=_FakeTokenizer())
    words = " ".join(f"word{index}" for index in range(500))
    chunks = split_text_chunks(words, max_tokens=100, overlap=20)
    assert len(chunks) >= 2
    assert all(chunk.strip() for chunk in chunks)

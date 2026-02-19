"""Snippet matching, display, and serialization tests."""

from clipstash.snippet import Snippet


class TestSnippet:
    def test_create_snippet(self) -> None:
        s = Snippet(title="undo commit", content="git reset --soft HEAD~1", tags=["git"])
        assert s.title == "undo commit"
        assert s.content == "git reset --soft HEAD~1"
        assert s.tags == ["git"]

    def test_default_tags_empty(self) -> None:
        s = Snippet(title="test", content="hello")
        assert s.tags == []

    def test_str_output(self) -> None:
        s = Snippet(title="undo commit", content="...", tags=["git"], id=1)
        assert "[1] undo commit (git)" == str(s)

    def test_str_no_tags(self) -> None:
        s = Snippet(title="test", content="...", id=5)
        assert "[5] test (no tags)" == str(s)

    def test_matches_title(self) -> None:
        s = Snippet(title="undo commit", content="git reset")
        assert s.matches("undo")
        assert s.matches("UNDO")  # case insensitive

    def test_matches_content(self) -> None:
        s = Snippet(title="test", content="git reset --soft HEAD~1")
        assert s.matches("reset")

    def test_matches_tag(self) -> None:
        s = Snippet(title="test", content="...", tags=["python", "loops"])
        assert s.matches("python")

    def test_no_match(self) -> None:
        s = Snippet(title="test", content="hello", tags=["python"])
        assert not s.matches("javascript")

    def test_to_dict_and_back(self) -> None:
        original = Snippet(title="test", content="hello", tags=["python"], id=3)
        data = original.to_dict()
        restored = Snippet.from_dict(data)
        assert restored.title == original.title
        assert restored.content == original.content
        assert restored.tags == original.tags
        assert restored.id == original.id

"""Storage, persistence, and import/export tests."""

import json

import pytest

from clipstash.store import SnippetStore


@pytest.fixture
def store(tmp_path) -> SnippetStore:  # type: ignore[no-untyped-def]
    """Use a separate snippet file for each test."""
    return SnippetStore(str(tmp_path / "test_snippets.json"))


class TestStore:
    def test_add_snippet(self, store: SnippetStore) -> None:
        snippet = store.add("undo commit", "git reset --soft HEAD~1", ["git"])
        assert snippet.id == 1
        assert snippet.title == "undo commit"

    def test_add_increments_id(self, store: SnippetStore) -> None:
        s1 = store.add("first", "content1")
        s2 = store.add("second", "content2")
        assert s1.id == 1
        assert s2.id == 2

    def test_get_by_id(self, store: SnippetStore) -> None:
        store.add("test", "content", ["python"])
        result = store.get(1)
        assert result is not None
        assert result.title == "test"

    def test_get_missing_returns_none(self, store: SnippetStore) -> None:
        assert store.get(999) is None

    def test_delete(self, store: SnippetStore) -> None:
        store.add("test", "content")
        assert store.delete(1) is True
        assert store.get(1) is None

    def test_delete_missing_returns_false(self, store: SnippetStore) -> None:
        assert store.delete(999) is False

    def test_search(self, store: SnippetStore) -> None:
        store.add("undo commit", "git reset", ["git"])
        store.add("list files", "ls -la", ["bash"])
        results = store.search("git")
        assert len(results) == 1
        assert results[0].title == "undo commit"

    def test_list_by_tag(self, store: SnippetStore) -> None:
        store.add("snippet 1", "content", ["python"])
        store.add("snippet 2", "content", ["javascript"])
        store.add("snippet 3", "content", ["python", "web"])
        results = store.list_by_tag("python")
        assert len(results) == 2

    def test_list_all(self, store: SnippetStore) -> None:
        store.add("one", "1")
        store.add("two", "2")
        assert len(store.list_all()) == 2

    def test_len(self, store: SnippetStore) -> None:
        store.add("one", "1")
        store.add("two", "2")
        assert len(store) == 2

    def test_contains(self, store: SnippetStore) -> None:
        store.add("test", "content")
        assert 1 in store
        assert 999 not in store

    def test_context_manager_saves(self, tmp_path) -> None:  # type: ignore[no-untyped-def]
        filepath = str(tmp_path / "ctx_test.json")

        with SnippetStore(filepath) as store:
            store.add("test", "content")

        with open(filepath) as f:
            data = json.load(f)
        assert len(data["snippets"]) == 1

    def test_persistence(self, tmp_path) -> None:  # type: ignore[no-untyped-def]
        filepath = str(tmp_path / "persist.json")

        store1 = SnippetStore(filepath)
        store1.add("test", "content")

        store2 = SnippetStore(filepath)
        assert len(store2) == 1
        assert store2.get(1) is not None

    def test_export_import(self, tmp_path) -> None:  # type: ignore[no-untyped-def]
        store1 = SnippetStore(str(tmp_path / "source.json"))
        store1.add("one", "content1", ["python"])
        store1.add("two", "content2", ["git"])

        export_path = str(tmp_path / "export.json")
        count = store1.export_to(export_path)
        assert count == 2

        store2 = SnippetStore(str(tmp_path / "target.json"))
        imported = store2.import_from(export_path)
        assert imported == 2
        assert len(store2) == 2

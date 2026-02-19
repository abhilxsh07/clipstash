"""JSON storage for snippets, including search and import/export."""

from __future__ import annotations

import json
from pathlib import Path

from clipstash.snippet import Snippet


class SnippetStore:
    """Keep snippets in a JSON file and assign IDs as they are added."""

    def __init__(self, filepath: str = "snippets.json") -> None:
        self._filepath = Path(filepath)
        self._snippets: list[Snippet] = []
        self._next_id: int = 1

        if self._filepath.exists():
            self._load()

    def __enter__(self) -> SnippetStore:
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:  # type: ignore[no-untyped-def]
        self.save()

    def __len__(self) -> int:
        return len(self._snippets)

    def __contains__(self, snippet_id: int) -> bool:
        return any(s.id == snippet_id for s in self._snippets)

    def add(self, title: str, content: str, tags: list[str] | None = None) -> Snippet:
        """Save a snippet with the next available ID."""
        snippet = Snippet(
            title=title,
            content=content,
            tags=tags or [],
            id=self._next_id,
        )
        self._snippets.append(snippet)
        self._next_id += 1
        self.save()
        return snippet

    def get(self, snippet_id: int) -> Snippet | None:
        """Return the snippet with this ID, or None if it does not exist."""
        for s in self._snippets:
            if s.id == snippet_id:
                return s
        return None

    def delete(self, snippet_id: int) -> bool:
        """Delete a snippet by ID. Return whether it was found."""
        for i, s in enumerate(self._snippets):
            if s.id == snippet_id:
                self._snippets.pop(i)
                self.save()
                return True
        return False

    def search(self, query: str) -> list[Snippet]:
        """Search titles, content, and tags."""
        return [s for s in self._snippets if s.matches(query)]

    def list_by_tag(self, tag: str) -> list[Snippet]:
        """Return snippets with a matching tag, ignoring case."""
        return [s for s in self._snippets if tag.lower() in [t.lower() for t in s.tags]]

    def list_all(self) -> list[Snippet]:
        """Return a copy of the snippet list."""
        return list(self._snippets)

    def save(self) -> None:
        """Write snippets and the next ID to disk."""
        data = {
            "next_id": self._next_id,
            "snippets": [s.to_dict() for s in self._snippets],
        }
        with open(self._filepath, "w") as f:
            json.dump(data, f, indent=2)

    def _load(self) -> None:
        """Read saved snippets, starting empty if the JSON cannot be loaded."""
        try:
            with open(self._filepath) as f:
                data = json.load(f)
            self._next_id = data.get("next_id", 1)
            self._snippets = [Snippet.from_dict(s) for s in data.get("snippets", [])]
        except (json.JSONDecodeError, KeyError):
            self._snippets = []
            self._next_id = 1

    def export_to(self, filepath: str) -> int:
        """Export snippets as a JSON array and return the number written."""
        data = [s.to_dict() for s in self._snippets]
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)
        return len(data)

    def import_from(self, filepath: str) -> int:
        """Import a JSON array with fresh IDs and return the number added."""
        with open(filepath) as f:
            data = json.load(f)

        count = 0
        for item in data:
            snippet = Snippet.from_dict(item)
            snippet.id = self._next_id
            self._snippets.append(snippet)
            self._next_id += 1
            count += 1

        self.save()
        return count

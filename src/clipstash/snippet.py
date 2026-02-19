from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Snippet:
    """A saved command or code fragment with a title and optional tags."""

    title: str
    content: str
    tags: list[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))
    id: int = 0

    def __str__(self) -> str:
        tags_str = ", ".join(self.tags) if self.tags else "no tags"
        return f"[{self.id}] {self.title} ({tags_str})"

    def matches(self, query: str) -> bool:
        """Match the title, content, or tags without regard to case."""
        q = query.lower()
        return (
            q in self.title.lower()
            or q in self.content.lower()
            or any(q in tag.lower() for tag in self.tags)
        )

    def to_dict(self) -> dict:
        """Return the fields stored in JSON."""
        return {
            "title": self.title,
            "content": self.content,
            "tags": self.tags,
            "created_at": self.created_at,
            "id": self.id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Snippet:
        """Load a snippet from its stored fields."""
        return cls(
            title=data["title"],
            content=data["content"],
            tags=data.get("tags", []),
            created_at=data.get("created_at", ""),
            id=data.get("id", 0),
        )

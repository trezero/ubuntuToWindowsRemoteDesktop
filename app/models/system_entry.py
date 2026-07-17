"""SQLAlchemy model for remote system entries."""

import json
from datetime import datetime
from typing import Any

from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()

VALID_SYSTEM_TYPES = ("windows", "linux", "linux_vnc", "macos")


class SystemEntry(Base):  # type: ignore[misc]
    """Represents a remote system connection entry."""

    __tablename__ = "systems"

    id: int = Column(Integer, primary_key=True, autoincrement=True)
    friendly_name: str = Column(String(255), nullable=False)
    system_type: str = Column(String(20), nullable=False)
    hostname: str = Column(String(255), nullable=False)
    port: int | None = Column(Integer, nullable=True)
    username: str = Column(String(255), nullable=False)
    notes: str | None = Column(Text, nullable=True)
    tags: str | None = Column(Text, nullable=True)
    display_preferences: str | None = Column(Text, nullable=True)
    advanced_flags: str | None = Column(Text, nullable=True)
    created_at: datetime = Column(DateTime, default=datetime.utcnow)
    updated_at: datetime = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def get_display_prefs(self) -> dict[str, Any]:
        """Parse display_preferences JSON string into a dictionary."""
        if not self.display_preferences:
            return {}
        try:
            return json.loads(self.display_preferences)
        except (json.JSONDecodeError, TypeError):
            return {}

    def set_display_prefs(self, prefs: dict[str, Any]) -> None:
        """Serialize a dictionary into the display_preferences JSON field."""
        self.display_preferences = json.dumps(prefs)

    def get_tags_list(self) -> list[str]:
        """Parse tags JSON string into a list."""
        if not self.tags:
            return []
        try:
            return json.loads(self.tags)
        except (json.JSONDecodeError, TypeError):
            return []

    def set_tags_list(self, tag_list: list[str]) -> None:
        """Serialize a list into the tags JSON field."""
        self.tags = json.dumps(tag_list)

    def get_advanced_flags_dict(self) -> dict[str, Any]:
        """Parse advanced_flags JSON string into a dictionary."""
        if not self.advanced_flags:
            return {}
        try:
            return json.loads(self.advanced_flags)
        except (json.JSONDecodeError, TypeError):
            return {}

    def set_advanced_flags_dict(self, flags: dict[str, Any]) -> None:
        """Serialize a dictionary into the advanced_flags JSON field."""
        self.advanced_flags = json.dumps(flags)

    def __repr__(self) -> str:
        return (
            f"<SystemEntry(id={self.id}, name='{self.friendly_name}', "
            f"type='{self.system_type}', host='{self.hostname}')>"
        )

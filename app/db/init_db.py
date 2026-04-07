"""Database initialisation — creates all tables."""

from app.db.session import get_engine
from app.models.system_entry import Base


def init_db() -> None:
    """Create all tables defined in the ORM metadata."""
    engine = get_engine()
    Base.metadata.create_all(engine)

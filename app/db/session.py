"""Database engine and session management."""

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app import config

_engine: Engine | None = None
_SessionFactory: sessionmaker | None = None


def get_engine() -> Engine:
    """Return a singleton SQLAlchemy engine for the SQLite database."""
    global _engine
    if _engine is None:
        _engine = create_engine(
            f"sqlite:///{config.DB_PATH}",
            echo=False,
            future=True,
        )
    return _engine


def get_session() -> Session:
    """Create and return a new SQLAlchemy session."""
    global _SessionFactory
    if _SessionFactory is None:
        _SessionFactory = sessionmaker(bind=get_engine())
    return _SessionFactory()

from collections.abc import Generator

from sqlalchemy.orm import Session

from app.db.session import get_db

__all__ = ["get_db", "DbSession"]


def DbSession() -> Generator[Session, None, None]:
    yield from get_db()

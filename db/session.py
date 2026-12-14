"""PostgreSQL connection setup and tenant-scoped transactions."""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from uuid import UUID

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.orm import Session


def create_database_engine() -> Engine:
    database_url = os.environ.get("FINCORE_DATABASE_URL")
    if not database_url:
        raise RuntimeError("Set FINCORE_DATABASE_URL before connecting to PostgreSQL")
    url = make_url(database_url)
    if url.drivername not in {"postgresql", "postgresql+psycopg"}:
        raise ValueError("FINCORE_DATABASE_URL must use PostgreSQL with Psycopg")
    return create_engine(url.set(drivername="postgresql+psycopg"), pool_pre_ping=True)


@contextmanager
def tenant_transaction(engine: Engine, tenant_id: UUID) -> Iterator[Session]:
    """Bind one trusted tenant ID to a transaction and commit on success."""
    with Session(engine) as session, session.begin():
        session.execute(
            text("SELECT set_config('fincore.tenant_id', :tenant_id, true)"),
            {"tenant_id": str(tenant_id)},
        )
        yield session

import os
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from usage_common.config import settings

# pool_pre_ping drops dead connections; pool_recycle avoids server-side idle cuts.
# statement_timeout / idle_in_transaction_session_timeout bound server-side query and
# transaction time so an abandoned request can't leave a query running forever on
# Postgres handling zombie query.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    pool_recycle=1800,
    connect_args={
        "options": "-c statement_timeout={0} -c idle_in_transaction_session_timeout={1}".format(
            os.getenv("DB_STATEMENT_TIMEOUT_MS", "30000"),
            os.getenv("DB_IDLE_TX_TIMEOUT_MS", "60000"),
        ),
    },
)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


@contextmanager
def session_scope() -> Session:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

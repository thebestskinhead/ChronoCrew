from contextlib import contextmanager
from sqlalchemy.orm import Session
from .connection import engine

@contextmanager
def session_scope() -> Session:
    """Provide a transactional scope around a series of operations."""
    sess = Session(engine)
    try:
        yield sess
        sess.commit()
    except Exception:
        sess.rollback()
        raise
    finally:
        sess.close()
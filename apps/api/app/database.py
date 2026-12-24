from __future__ import annotations
import os
from pathlib import Path
from sqlalchemy import MetaData, create_engine, event
from sqlalchemy.engine import Engine

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB = ROOT / 'database' / 'acl_roots.sqlite3'
DATABASE_URL = os.getenv('DATABASE_URL')
if not DATABASE_URL:
    # SQLite is deliberately opened read-only: the public API cannot edit lexicon records.
    DATABASE_URL = f"sqlite:///file:{DEFAULT_DB}?mode=ro&uri=true"
connect_args = {'check_same_thread': False, 'timeout': 10} if DATABASE_URL.startswith('sqlite') else {}
engine: Engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
metadata = MetaData()

@event.listens_for(engine, 'connect')
def configure_sqlite(dbapi_connection, _):
    if DATABASE_URL.startswith('sqlite'):
        cursor = dbapi_connection.cursor()
        cursor.execute('PRAGMA query_only=ON')
        cursor.execute('PRAGMA foreign_keys=ON')
        cursor.close()


def tables():
    metadata.reflect(bind=engine, only=['roots', 'sources', 'root_sources', 'meanings', 'root_variants', 'derivatives'])
    return metadata.tables

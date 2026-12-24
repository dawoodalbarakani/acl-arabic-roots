from pathlib import Path
import sqlite3

HERE = Path(__file__).resolve().parent
DB = HERE / "acl_roots.sqlite3"
SCHEMA = HERE / "schema.sql"
SEED = HERE / "seed_sources.sql"

def build():
    con = sqlite3.connect(DB)
    try:
        con.execute("PRAGMA foreign_keys=ON")
        con.executescript(SCHEMA.read_text(encoding="utf-8"))
        con.executescript(SEED.read_text(encoding="utf-8"))
        con.commit()
        integrity = con.execute("PRAGMA integrity_check").fetchone()[0]
        fk_errors = con.execute("PRAGMA foreign_key_check").fetchall()
        tables = con.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchone()[0]
        sources = con.execute("SELECT COUNT(*) FROM sources").fetchone()[0]
        roots = con.execute("SELECT COUNT(*) FROM roots").fetchone()[0]
        if integrity != "ok" or fk_errors:
            raise RuntimeError(f"Database validation failed: {integrity}; foreign keys: {fk_errors}")
        print(f"Database: {DB}")
        print(f"Tables: {tables}; source records: {sources}; root records: {roots}")
        print(f"Integrity: {integrity}; foreign key errors: {len(fk_errors)}")
    finally:
        con.close()

if __name__ == "__main__":
    build()

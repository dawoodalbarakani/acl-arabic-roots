from pathlib import Path
import sqlite3
DB = Path(__file__).with_name("acl_roots.sqlite3")
SCHEMA = Path(__file__).with_name("schema.sql")
def build():
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys=ON")
    con.executescript(SCHEMA.read_text(encoding="utf-8"))
    con.commit()
    result = con.execute("PRAGMA integrity_check").fetchone()[0]
    tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    con.close()
    if result != "ok":
        raise RuntimeError(result)
    print(f"Created {DB}; tables={len(tables)}; integrity={result}")
if __name__ == "__main__":
    build()

import sqlite3
import sys
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent
db_path = repo_root / "apps" / "backend" / "prisma" / "dev.db"

if not db_path.exists():
    print("DB not found at:", db_path)
    sys.exit(1)

conn = sqlite3.connect(db_path)
try:
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    print("Found", len(tables), "tables:")
    for t in sorted(tables):
        quoted = '"' + t.replace('"', '""') + '"'
        count = conn.execute(f"SELECT COUNT(*) FROM {quoted}").fetchone()[0]
        print(f"  - {t}: {count} rows")
finally:
    conn.close()

import sqlite3
import os

db_path = r"Academix-School-Management-System-At-Industrial-Grade-main\apps\backend\prisma\dev.db"
if not os.path.exists(db_path):
    print("DB not found at:", db_path)
else:
    conn = sqlite3.connect(db_path)
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    print("Found", len(tables), "tables:")
    for t in sorted(tables):
        count = conn.execute(f"SELECT COUNT(*) FROM `{t}`").fetchone()[0]
        print(f"  - {t}: {count} rows")

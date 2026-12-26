import sqlite3

db_path = r"C:\Users\19835\Documents\LCEDA-Pro\projects\Wireless_7_1_Audio_Hub_copy.eprj2"
conn = sqlite3.connect(db_path)
cur = conn.cursor()
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print("Tables in eprj2:", tables)
for t in tables:
    count = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"  {t}: {count} rows")
conn.close()

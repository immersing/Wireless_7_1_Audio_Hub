import sqlite3

conn = sqlite3.connect(r'C:\Users\19835\Documents\LCEDA-Pro\projects\Wireless_7_1_Sub_Board_Template.eprj2')
cur = conn.cursor()
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
matching = []
old_uuid = '1361ff43d7ccc45817ceaaab10337bf42e5bc39265c73d2827665c5762cf0c64'
for t in tables:
    try:
        cols = [c[1] for c in cur.execute(f'PRAGMA table_info({t})').fetchall()]
        for c in cols:
            cnt = cur.execute(f"SELECT COUNT(*) FROM {t} WHERE CAST({c} AS TEXT) LIKE ?", (f'%{old_uuid}%',)).fetchone()[0]
            if cnt > 0:
                matching.append((t, c, cnt))
    except Exception as e:
        pass
print('Tables referencing project uuid:', matching)
conn.close()

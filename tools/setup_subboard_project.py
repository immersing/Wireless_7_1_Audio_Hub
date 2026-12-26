import sqlite3
import shutil
import os

src_eprj2 = r"C:\Users\19835\Documents\LCEDA-Pro\projects\Wireless_7_1_Audio_Hub_copy.eprj2"
dst_eprj2 = r"C:\Users\19835\Documents\LCEDA-Pro\projects\Wireless_7_1_Sub_Board.eprj2"
empty_folder = r"C:\Users\19835\Documents\LCEDA-Pro\projects\Wireless_7_1_Sub_Board"

# 1. Remove empty folder if it exists
if os.path.exists(empty_folder) and os.path.isdir(empty_folder):
    shutil.rmtree(empty_folder)
    print("Removed old empty Wireless_7_1_Sub_Board directory")

# 2. Copy source project to dst
shutil.copyfile(src_eprj2, dst_eprj2)
print("Copied project database to Wireless_7_1_Sub_Board.eprj2")

# 3. Update UUIDs and project name in dst database
old_uuid = "1361ff43d7ccc45817ceaaab10337bf42e5bc39265c73d2827665c5762cf0c64"
new_uuid = "9cbe564ec6e41c5efc903edc8d0240ce9fb26992e6d8ac6179bb4b9fd8a929ad"
new_name = "Wireless_7_1_Sub_Board"

conn = sqlite3.connect(dst_eprj2)
cur = conn.cursor()

cur.execute("UPDATE projects SET uuid = ?, name = ? WHERE uuid = ?", (new_uuid, new_name, old_uuid))
cur.execute("UPDATE project_members SET project_uuid = ? WHERE project_uuid = ?", (new_uuid, old_uuid))
cur.execute("UPDATE branches SET project_uuid = ? WHERE project_uuid = ?", (new_uuid, old_uuid))
cur.execute("UPDATE project_images SET project_uuid = ? WHERE project_uuid = ?", (new_uuid, old_uuid))
cur.execute("UPDATE project_structures SET project_uuid = ? WHERE project_uuid = ?", (new_uuid, old_uuid))

conn.commit()
print("Updated project UUID and Name successfully!")

# Verify
row = cur.execute("SELECT uuid, name FROM projects;").fetchone()
print("New Project Row:", row)
conn.close()

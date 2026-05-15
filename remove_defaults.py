import sqlite3
db_path = r'sora_manager.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("DELETE FROM accounts WHERE id LIKE '%_default'")
conn.commit()
print('Đã xoá các tài khoản default ảo:', cursor.rowcount)
conn.close()

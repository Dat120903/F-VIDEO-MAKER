import sqlite3
import os

db_path = "sora_manager.db"
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("UPDATE accounts SET quota_used_today = 0, status = 'active' WHERE platform = 'grok' OR id LIKE 'acc_grok_%' OR profile_name LIKE '%grok%'")
    rows_affected = cursor.rowcount
    conn.commit()
    conn.close()
    print(f"Đã reset số lần sử dụng cho {rows_affected} tài khoản Grok về 0 và kích hoạt lại Status.")
else:
    print("Không tìm thấy sora_manager.db")

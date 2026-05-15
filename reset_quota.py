import sqlite3
try:
    conn = sqlite3.connect('sora_manager.db', timeout=2)
    conn.execute('UPDATE accounts SET quota_used_today = 0, last_used_at = 0, consecutive_failures = 0')
    conn.commit()
    print('SUCCESS')
except Exception as e:
    print('ERROR:', e)

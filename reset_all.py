import sqlite3
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
conn = sqlite3.connect('sora_manager.db')

# Reset account status AND QUOTA
conn.execute("UPDATE accounts SET status='AVAILABLE', quota_used_today=0")
conn.commit()
print('Da reset account thanh AVAILABLE + Reset Quota!')

# Xoa het jobs
conn.execute('DELETE FROM jobs')
conn.commit()
print('Da xoa het jobs!')

conn.close()

# Xoa queue_items.json (GUI queue persistence)
queue_file = os.path.join('sora_tool', 'queue_items.json')
if os.path.exists(queue_file):
    os.remove(queue_file)
    print('Da xoa queue_items.json!')
else:
    print('queue_items.json khong ton tai.')

"""Debug: check all drafts for successful ones with download URLs."""
import json, os
os.chdir(r'c:\Users\thanh\AIVideo')
from curl_cffi import requests as curl_requests

cookie_path = "auth/thanhdat120903_cookies.json"
with open(cookie_path) as f:
    cookies = json.load(f)

session = curl_requests.Session(impersonate="chrome120")
for c in cookies:
    session.cookies.set(c["name"], c["value"], domain=c.get("domain", ".chatgpt.com"))

r = session.get("https://sora.chatgpt.com/api/auth/session")
token = r.json().get("accessToken", "")
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

# Get ALL drafts
r = session.get("https://sora.chatgpt.com/backend/project_y/profile/drafts", headers=headers)
drafts = r.json().get("items", [])
print(f"Total drafts: {len(drafts)}")

for i, d in enumerate(drafts):
    kind = d.get("kind", "?")
    task_id = d.get("task_id", "N/A")
    err = d.get("error_reason", "")
    print(f"\n[{i}] kind={kind}, task_id={task_id}, error_reason={err}")
    
    if kind != "sora_error":
        # This is a successful draft! Get full detail
        draft_id = d.get("id")
        print(f"    SUCCESS! id={draft_id}")
        r2 = session.post(f"https://sora.chatgpt.com/backend/project_y/profile/drafts/{draft_id}/read", headers=headers)
        if r2.status_code == 200:
            detail = r2.json()
            print(f"    Detail keys: {sorted(detail.keys())}")
            print(f"    downloadable_url: {str(detail.get('downloadable_url', 'N/A'))[:150]}")
            if 'encodings' in detail:
                enc = detail['encodings']
                print(f"    encodings keys: {sorted(enc.keys())}")
                for ek, ev in enc.items():
                    if isinstance(ev, dict) and 'path' in ev:
                        print(f"    encodings.{ek}.path = {str(ev['path'])[:150]}")
            # Dump full JSON
            print(f"    Full JSON:")
            print(json.dumps(detail, indent=2)[:3000])
        else:
            print(f"    Read failed: {r2.status_code}")

# Also check the OTHER account (sora_2)
print("\n\n=== Checking sora_2_cookies.json ===")
cookie_path2 = "auth/sora_2_cookies.json"
try:
    with open(cookie_path2) as f:
        raw = json.load(f)
    # Check format
    if isinstance(raw, list) and raw and isinstance(raw[0], dict) and "name" in raw[0]:
        print("Format: list of {name, value, domain}")
    elif isinstance(raw, dict):
        print(f"Format: dict with keys {list(raw.keys())[:5]}")
    else:
        print(f"Format: unknown, type={type(raw)}, first={type(raw[0]) if isinstance(raw, list) else 'n/a'}")
except Exception as e:
    print(f"Error: {e}")

print("\nDONE!")

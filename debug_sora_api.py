"""Debug script: dump Sora pending/v2 and drafts API structures using curl_cffi."""
import json
import os
import sys
os.chdir(r'c:\Users\thanh\AIVideo')
sys.path.insert(0, '.')

from curl_cffi import requests as curl_requests

auth_dir = "auth"
# Use the cookies that worked (Daan Lucas = sora_2 or similar)
cookie_files = sorted([f for f in os.listdir(auth_dir) if f.endswith("_cookies.json")])
print(f"Cookie files: {cookie_files}")

def load_cookies(path):
    with open(path, "r") as f:
        return json.load(f)

def try_account(cookie_path):
    cookies = load_cookies(cookie_path)
    session = curl_requests.Session(impersonate="chrome120")
    for c in cookies:
        session.cookies.set(c["name"], c["value"], domain=c.get("domain", ".chatgpt.com"))
    
    # Get bearer token
    r = session.get("https://sora.chatgpt.com/api/auth/session")
    if r.status_code != 200:
        print(f"  Auth failed: {r.status_code}")
        return False
    session_data = r.json()
    user = session_data.get("user", {}).get("name", "?")
    token = session_data.get("accessToken", "")
    if not token:
        print(f"  No accessToken in session response")
        return False
    print(f"  Auth OK: {user}, token_len={len(token)}")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    
    # 1. Pending
    print(f"\n  --- PENDING/V2 ---")
    r = session.get("https://sora.chatgpt.com/backend/nf/pending/v2", headers=headers)
    if r.status_code == 200:
        data = r.json()
        items = data if isinstance(data, list) else data.get("items", [])
        print(f"  Items: {len(items)}")
        for i, item in enumerate(items[:3]):
            print(f"    [{i}] keys={sorted(item.keys())}")
            print(f"        id={item.get('id')}")
            print(f"        status={item.get('status')}")
            print(f"        progress_pct={item.get('progress_pct')}")
    else:
        print(f"  HTTP {r.status_code}: {r.text[:200]}")
        if r.status_code == 401:
            return False  # Token expired, try next account
    
    # 2. Drafts
    print(f"\n  --- DRAFTS ---")
    r = session.get("https://sora.chatgpt.com/backend/project_y/profile/drafts", headers=headers)
    if r.status_code == 200:
        data = r.json()
        items = data.get("items", []) if isinstance(data, dict) else []
        print(f"  Items: {len(items)}")
        for i, item in enumerate(items[:5]):
            print(f"\n    [{i}] TOP-LEVEL keys={sorted(item.keys())}")
            print(f"        id={item.get('id')}")
            print(f"        task_id={item.get('task_id', 'N/A')}")
            dl = item.get('downloadable_url', 'N/A')
            print(f"        downloadable_url={str(dl)[:120]}")
            print(f"        url={str(item.get('url', 'N/A'))[:120]}")
            
            gens = item.get("generations", [])
            if gens:
                print(f"        generations: {len(gens)}")
                for j, gen in enumerate(gens[:3]):
                    print(f"          gen[{j}] keys={sorted(gen.keys())}")
                    print(f"            id={gen.get('id')}")
                    print(f"            task_id={gen.get('task_id', 'N/A')}")
                    print(f"            generation_id={gen.get('generation_id', 'N/A')}")
                    print(f"            downloadable_url={str(gen.get('downloadable_url', 'N/A'))[:120]}")
                    if 'encodings' in gen:
                        enc = gen['encodings']
                        print(f"            encodings keys={sorted(enc.keys())}")
                        for ek, ev in enc.items():
                            if isinstance(ev, dict) and 'path' in ev:
                                print(f"            encodings.{ek}.path={str(ev['path'])[:120]}")
            
            if 'encodings' in item:
                enc = item['encodings']
                print(f"        TOP encodings keys={sorted(enc.keys())}")
                for ek, ev in enc.items():
                    if isinstance(ev, dict) and 'path' in ev:
                        print(f"        encodings.{ek}.path={str(ev['path'])[:120]}")
    else:
        print(f"  HTTP {r.status_code}: {r.text[:200]}")
    
    return True

for cf in cookie_files:
    path = os.path.join(auth_dir, cf)
    print(f"\n{'='*60}")
    print(f"Account: {cf}")
    try:
        if try_account(path):
            break
    except Exception as e:
        print(f"  SKIP: {e}")
        continue

print("\nDONE!")

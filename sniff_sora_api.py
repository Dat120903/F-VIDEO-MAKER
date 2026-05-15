"""
Sora API Network Sniffer
========================
Mo browser voi cookie cua ban, ban thao tac tay tren Sora.
Script se bat TAT CA request/response API va luu vao file JSON.

Cach dung:
  python sniff_sora_api.py

Sau khi browser mo:
  1. Tao video (nhap prompt, chon settings, bam Generate)
  2. Cho video xong
  3. Download video
  4. Dong browser (hoac bam Ctrl+C)

Ket qua luu tai: sora_api_captured.json
"""
import asyncio
import json
import os
import sys
import time
from datetime import datetime

sys.path.insert(0, r"c:\Users\thanh\AIVideo")
from playwright.async_api import async_playwright

COOKIE_FILE = r"c:\Users\thanh\AIVideo\auth\sora_1_cookies.json"
OUTPUT_FILE = r"c:\Users\thanh\AIVideo\sora_api_captured.json"

# Only capture requests to these domains
CAPTURE_DOMAINS = [
    "sora.chatgpt.com",
    "chatgpt.com", 
    "openai.com",
    "oaiusercontent.com",
]

# Skip these noisy paths
SKIP_PATHS = [
    "/cdn-cgi/",
    "/assets/",
    "/static/",
    "/_next/static/",
    "/_next/image",
    "/favicon",
    ".js",
    ".css",
    ".png",
    ".jpg",
    ".svg",
    ".woff",
    ".woff2",
    "/analytics",
    "/log",
    "/telemetry",
]

captured_requests = []
request_map = {}  # url -> request data (to match with response)


def should_capture(url: str) -> bool:
    """Check if this URL should be captured."""
    from urllib.parse import urlparse
    parsed = urlparse(url)
    
    # Must be from our target domains
    domain_match = any(d in parsed.netloc for d in CAPTURE_DOMAINS)
    if not domain_match:
        return False
    
    # Skip noisy static files
    path_lower = parsed.path.lower()
    if any(skip in path_lower for skip in SKIP_PATHS):
        return False
    
    return True


async def main():
    pw = await async_playwright().start()
    
    # Find Chrome
    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe")
    ]
    chrome_exe = None
    for p in chrome_paths:
        if os.path.exists(p):
            chrome_exe = p
            break
    
    print("=" * 60)
    print("SORA API NETWORK SNIFFER")
    print("=" * 60)
    print(f"Cookie file: {COOKIE_FILE}")
    print(f"Output file: {OUTPUT_FILE}")
    print()
    
    browser = await pw.chromium.launch(
        executable_path=chrome_exe,
        headless=False,
        slow_mo=50,
        args=["--disable-blink-features=AutomationControlled"]
    )
    
    context = await browser.new_context(
        storage_state=COOKIE_FILE,
        viewport={"width": 1280, "height": 800},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    
    page = await context.new_page()
    await page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    # ===== INTERCEPT ALL REQUESTS =====
    async def on_request(request):
        url = request.url
        if not should_capture(url):
            return
        
        method = request.method
        headers = dict(request.headers)
        
        # Try to get POST body
        post_data = None
        try:
            post_data = request.post_data
            if post_data:
                try:
                    post_data = json.loads(post_data)
                except:
                    pass  # Keep as string if not JSON
        except:
            pass
        
        entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "request",
            "method": method,
            "url": url,
            "headers": headers,
            "post_data": post_data,
        }
        
        # Store for response matching
        request_map[id(request)] = entry
        
        # Log to console
        short_url = url.split("?")[0] if "?" in url else url
        body_preview = ""
        if post_data and isinstance(post_data, dict):
            body_preview = f" | body_keys={list(post_data.keys())}"
        elif post_data and isinstance(post_data, str):
            body_preview = f" | body={post_data[:100]}"
        
        print(f"[REQ] {method} {short_url}{body_preview}", flush=True)
    
    async def on_response(response):
        url = response.url
        if not should_capture(url):
            return
        
        status = response.status
        headers = dict(response.headers)
        
        # Try to get response body
        body = None
        content_type = headers.get("content-type", "")
        
        if "json" in content_type or "text" in content_type:
            try:
                text = await response.text()
                try:
                    body = json.loads(text)
                except:
                    body = text[:2000]  # Truncate large text
            except:
                body = f"<could not read body, status={status}>"
        elif "video" in content_type or "octet-stream" in content_type:
            body = f"<binary content, content-type={content_type}, content-length={headers.get('content-length', 'unknown')}>"
        else:
            try:
                text = await response.text()
                if len(text) < 5000:
                    try:
                        body = json.loads(text)
                    except:
                        body = text[:2000]
                else:
                    body = f"<large response, {len(text)} chars>"
            except:
                body = f"<could not read, content-type={content_type}>"
        
        # Find matching request
        request = response.request
        req_entry = request_map.pop(id(request), None)
        
        entry = {
            "timestamp": datetime.now().isoformat(),
            "method": request.method,
            "url": url,
            "status": status,
            "request_headers": req_entry.get("headers", {}) if req_entry else {},
            "request_body": req_entry.get("post_data") if req_entry else None,
            "response_headers": headers,
            "response_body": body,
        }
        
        captured_requests.append(entry)
        
        # Log to console
        short_url = url.split("?")[0] if "?" in url else url
        body_preview = ""
        if body and isinstance(body, dict):
            body_preview = f" | keys={list(body.keys())[:5]}"
        elif body and isinstance(body, str) and len(body) < 200:
            body_preview = f" | {body[:100]}"
        
        print(f"[RES] {status} {request.method} {short_url}{body_preview}", flush=True)
        
        # Auto-save after each response
        save_captured()
    
    def save_captured():
        """Save captured data to JSON file."""
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(captured_requests, f, indent=2, ensure_ascii=False, default=str)
    
    # Register listeners
    page.on("request", on_request)
    page.on("response", on_response)
    
    # Navigate to Sora
    print("\n[SNIFFER] Navigating to sora.chatgpt.com/drafts...", flush=True)
    print("[SNIFFER] HAY THAO TAC TAY TREN BROWSER:", flush=True)
    print("  1. Nhap prompt va bam Generate", flush=True)
    print("  2. Cho video render xong", flush=True)
    print("  3. Download video", flush=True)
    print("  4. Dong browser khi xong\n", flush=True)
    
    await page.goto("https://sora.chatgpt.com/drafts", wait_until="domcontentloaded")
    
    # Wait for Cloudflare
    for i in range(15):
        title = await page.title()
        if "just a moment" in title.lower() or "verify" in title.lower():
            print(f"[SNIFFER] Cloudflare challenge... ({i+1}/15)", flush=True)
            await asyncio.sleep(3)
        else:
            break
    
    print(f"[SNIFFER] Page loaded: {await page.title()}", flush=True)
    print(f"[SNIFFER] Dang bat traffic... (Ctrl+C de dung)\n", flush=True)
    
    # Keep browser open until user closes it or Ctrl+C
    try:
        while True:
            # Check if browser is still open
            try:
                await page.title()
            except:
                print("\n[SNIFFER] Browser da dong.", flush=True)
                break
            await asyncio.sleep(2)
    except KeyboardInterrupt:
        print("\n[SNIFFER] Ctrl+C detected, dang luu...", flush=True)
    
    # Final save
    save_captured()
    
    print(f"\n{'=' * 60}")
    print(f"DA BAT DUOC {len(captured_requests)} API CALLS")
    print(f"Luu tai: {OUTPUT_FILE}")
    print(f"{'=' * 60}")
    
    # Print summary
    print("\nTom tat cac endpoint:")
    endpoints = {}
    for req in captured_requests:
        key = f"{req['method']} {req['url'].split('?')[0]}"
        if key not in endpoints:
            endpoints[key] = 0
        endpoints[key] += 1
    
    for ep, count in sorted(endpoints.items()):
        print(f"  [{count}x] {ep}")
    
    try:
        await browser.close()
    except:
        pass
    await pw.stop()

if __name__ == "__main__":
    asyncio.run(main())

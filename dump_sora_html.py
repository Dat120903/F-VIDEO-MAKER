import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright

COOKIE_FILE = Path(__file__).parent / "auth" / "sora_1_cookies.json"

async def main():
    print("=" * 60)
    print("DUMPING SORA DRAFTS HTML")
    print("=" * 60)
    
    with open(COOKIE_FILE, 'r', encoding='utf-8') as f:
        storage_state = json.load(f)
        
    pw = await async_playwright().start()
    browser = await pw.chromium.launch(headless=False)
    context = await browser.new_context(storage_state=storage_state, viewport={'width': 1280, 'height': 800})
    page = await context.new_page()
    
    print("[1] Navigating to drafts page...")
    await page.goto("https://sora.chatgpt.com/drafts", wait_until="domcontentloaded")
    await asyncio.sleep(6)
    
    print("[2] Getting HTML...")
    html = await page.content()
    
    with open("sora_drafts.html", "w", encoding="utf-8") as f:
        f.write(html)
        
    print(f"Saved {len(html)} bytes to sora_drafts.html")
        
    await browser.close()
    await pw.stop()

if __name__ == "__main__":
    asyncio.run(main())

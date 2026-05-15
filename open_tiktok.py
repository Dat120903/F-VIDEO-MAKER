import asyncio
import json
import traceback
from camoufox.async_api import AsyncCamoufox

async def check():
    path = r"C:\Users\thanh\.sora_tool\auth\tiktok_1_cookies.json"
    try:
        with open(path, 'r', encoding='utf-8') as f:
            state = json.load(f)
            
        print("[*] Opening Camoufox with cookie file...")
        # Force open browser
        camoufox = AsyncCamoufox(headless=False)
        async with camoufox as browser:
            context = await browser.new_context(storage_state=state)
            page = await context.new_page()
            
            print("[*] Going to TikTok profile...")
            await page.goto("https://www.tiktok.com/@me")
            
            print("[*] Waiting for 10 minutes so user can check...")
            await asyncio.sleep(600)
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(check())

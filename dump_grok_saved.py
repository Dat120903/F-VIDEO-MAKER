import asyncio
import json
from playwright.async_api import async_playwright
async def dump_grok_saved_camoufox():
    cookie_path = "auth/grok_4_cookies.json"
    
    # Khởi tạo Camoufox
    from camoufox.async_api import AsyncCamoufox
    
    camoufox = AsyncCamoufox(headless=False)
    browser = await camoufox.__aenter__()
    context = browser.contexts[0] if browser.contexts else await browser.new_context()
        
    # Load cookie
    try:
        with open(cookie_path, "r") as f:
            state = json.load(f)
            await context.add_cookies(state.get("cookies", []))
            print(f"Đã nạp {len(state.get('cookies', []))} cookies")
    except Exception as e:
        print(f"Lỗi nạp cookie: {e}")

    page = await context.new_page()
    
    print("Navigating to https://grok.com/imagine/saved...")
    await page.goto("https://grok.com/imagine/saved", wait_until="domcontentloaded")
    
    print("Đợi 15 giây để trang nạp xong hoàn toàn...")
    await asyncio.sleep(15)
    
    print("Dumping HTML...")
    html = await page.content()
    with open("grok_saved_dump.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Done! HTML saved to grok_saved_dump.html")
    
    await camoufox.__aexit__(None, None, None)

if __name__ == "__main__":
    asyncio.run(dump_grok_saved_camoufox())

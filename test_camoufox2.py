import asyncio
import json
import sqlite3
import sys

# Windows workaround for event loop closed error
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from camoufox.async_api import AsyncCamoufox

async def main():
    print("Launching Camoufox...")
    try:
        async with AsyncCamoufox(headless=True) as browser:
            print("Browser launched!")
            context = await browser.new_context()
            page = await context.new_page()
            
            # Load cookies
            try:
                conn = sqlite3.connect("sora_manager.db")
                c = conn.cursor()
                c.execute("SELECT cookie_bundle FROM accounts WHERE id='acc_sora_1'")
                row = c.fetchone()
                if row and row[0]:
                    cookies = json.loads(row[0])
                    # format cookies
                    valid_cookies = []
                    for ck in cookies:
                        if not isinstance(ck, dict): continue
                        cookie = {
                            "name": ck.get("name"),
                            "value": ck.get("value"),
                            "domain": ck.get("domain", ".chatgpt.com"),
                            "path": ck.get("path", "/")
                        }
                        if "expirationDate" in ck: cookie["expires"] = float(ck["expirationDate"])
                        if "secure" in ck: cookie["secure"] = bool(ck["secure"])
                        if "httpOnly" in ck: cookie["httpOnly"] = bool(ck["httpOnly"])
                        valid_cookies.append(cookie)
                    await context.add_cookies(valid_cookies)
                    print("Cookies added!")
            except Exception as e:
                print(f"Cookie load error: {e}")
                
            print("Navigating to Sora...")
            await page.goto("https://sora.chatgpt.com/drafts")
            await asyncio.sleep(5)
            title = await page.title()
            print(f"Title: {title}")
            print(f"URL: {page.url}")
            
            if "login" in page.url or "auth" in page.url:
                print("FAILED - Redirected to login")
            else:
                print("SUCCESS - Auth OK!")
    except Exception as e:
        print(f"Error during execution: {e}")

if __name__ == "__main__":
    asyncio.run(main())

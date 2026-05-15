import asyncio
from playwright.async_api import async_playwright
import os
import sys

import platformdirs

# KHẮC PHỤC LỖI TÌM FILE .EXE (Dùng đúng Cache của App)
_original_user_cache_dir = platformdirs.user_cache_dir
def custom_user_cache_dir(appname=None, *args, **kwargs):
    if appname == "camoufox":
        base_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base_dir, "sora_tool", ".camoufox_cache")
    return _original_user_cache_dir(appname, *args, **kwargs)
platformdirs.user_cache_dir = custom_user_cache_dir

# PHẢI IMPORT CAMOUFOX SAU KHI ĐÃ ĐÁNH TRÁO THƯ MỤC
from camoufox.async_api import AsyncCamoufox

async def main():
    print("Starting Grok Debug Browser (Camoufox - Anti Bot)...")
    
    # Sử dụng tệp cookies Grok nếu có để tự động login
    cookie_path = "auth/grok_3_cookies.json"
    context_args = {"viewport": {"width": 1280, "height": 800}}
    if os.path.exists(cookie_path):
        context_args["storage_state"] = cookie_path
        print(f"Found Cookie: {cookie_path}")
        
    async with AsyncCamoufox(headless=False) as browser:
        context = await browser.new_context(**context_args)
        page = await context.new_page()
        
        # Bắt sự kiện console từ JS truyền về Python
        def handle_console(msg):
            if msg.text.startswith("<"):
                print(f"[CLICKED ON]: {msg.text}")
                with open("grok_click_log.txt", "a", encoding="utf-8") as f:
                    f.write(msg.text + "\n")
                    
        page.on("console", handle_console)
        
        await page.goto("https://grok.com/imagine")
        
        print("="*60)
        print("BROWSER IS OPEN!")
        print("Please interact manually (Upload image, type prompt, click create...).")
        print("Every click you make will dump the HTML target element to this console and grok_click_log.txt.")
        print("When you finish creating a video, close the browser.")
        print("="*60)
        
        # Tiêm mã Javascript để lắng nghe sự kiện Click của người dùng và gửi về Console
        await page.add_init_script("""
            document.addEventListener('click', (e) => {
                let target = e.target;
                let btn = target.closest('button') || target.closest('a') || target.closest('div[role="button"]') || target;
                let info = btn.outerHTML;
                if (info.length > 800) {
                    info = info.substring(0, 800) + '...';
                }
                console.log(info);
            }, true);
        """)
        
        # Chờ trình duyệt đóng
        while not page.is_closed():
            await asyncio.sleep(1)
            
        print("Closed debug browser.")

if __name__ == "__main__":
    asyncio.run(main())

import asyncio
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        # Launch using Profile_1
        browser = await p.chromium.launch_persistent_context(
            user_data_dir=r"C:\Users\thanh\AppData\Local\SoraTool\Profile_1",
            headless=True
        )
        page = await browser.new_page()
        await page.goto("https://sora.com/drafts")
        await asyncio.sleep(5)
        
        # Open Settings Menu
        await page.evaluate('''() => {
            const btns = Array.from(document.querySelectorAll('button'));
            const btn = btns.find(b => (b.getAttribute('aria-label') || '').toLowerCase().includes('cài đặt'));
            if (btn) btn.click();
        }''')
        await asyncio.sleep(2)
        
        # Get all text inside the settings menu
        text = await page.evaluate('''() => {
            const menu = document.querySelector('[role="menu"]') || document.querySelector('[data-radix-menu-content]');
            return menu ? menu.innerText : "No menu found";
        }''')
        print("SETTINGS MENU CONTENT:")
        print(text)
        await browser.close()
        
asyncio.run(run())

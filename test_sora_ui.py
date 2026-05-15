import asyncio
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch_persistent_context(
            user_data_dir=r"C:\Users\thanh\AppData\Local\SoraTool\Profile_1",
            headless=False
        )
        page = await browser.new_page()
        await page.goto("https://sora.com/drafts")
        await asyncio.sleep(8)
        
        # Click settings
        await page.evaluate('''() => {
            const btns = Array.from(document.querySelectorAll('button'));
            const btn = btns.find(b => {
                let aria = (b.getAttribute('aria-label') || '').toLowerCase();
                return aria.includes('cài đặt') || aria.includes('settings');
            });
            if (btn) btn.click();
        }''')
        await asyncio.sleep(2)
        
        text = await page.evaluate('''() => {
            const menu = document.querySelector('[role="menu"]') || document.querySelector('[data-radix-menu-content]');
            return menu ? menu.innerText : "No menu found";
        }''')
        print("SETTINGS:")
        print(text)
        await browser.close()
        
asyncio.run(run())

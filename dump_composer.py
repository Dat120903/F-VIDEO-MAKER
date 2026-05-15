import asyncio
from playwright.async_api import async_playwright
import os

async def dump_composer():
    async with async_playwright() as p:
        user_data_dir = os.path.join(os.getcwd(), 'chrome_data', 'profile_1')
        print(f"Using profile at {user_data_dir}")
        browser = await p.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=False,
            channel="chrome",
            args=['--no-sandbox']
        )
        page = browser.pages[0] if browser.pages else await browser.new_page()
        
        print("Navigating to explore...")
        await page.goto('https://sora.chatgpt.com/explore', timeout=60000)
        
        print("Waiting for textarea...")
        await page.wait_for_selector('[contenteditable="true"], textarea', timeout=60000)
        
        print("Typing text...")
        await page.focus('[contenteditable="true"], textarea')
        await page.keyboard.type('giới thiệu quyển sách này')
        await asyncio.sleep(2)
        
        print("Evaluating composer HTML...")
        composer = await page.evaluate('''() => {
            const el = document.querySelector('[contenteditable="true"], textarea');
            if (!el) return "No textarea found";
            // Get a few levels up to get the whole composer bar
            let container = el;
            for(let i=0; i<4; i++) {
                if(container.parentElement) container = container.parentElement;
            }
            return container.outerHTML;
        }''')
        
        with open('composer_dump.html', 'w', encoding='utf-8') as f:
            f.write(composer)
            
        print("Dumped to composer_dump.html")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(dump_composer())

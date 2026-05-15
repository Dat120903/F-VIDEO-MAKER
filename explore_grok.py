import asyncio
import os
import json
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

async def run():
    profile_path = os.path.join(os.environ.get('LOCALAPPDATA', 'C:'), 'SoraTool', 'Profile_grok_2')
    
    # Chrome paths
    paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe")
    ]
    chrome_exe = next((p for p in paths if os.path.exists(p)), "chrome")

    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            profile_path,
            headless=False,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-extensions",
                "--disable-popup-blocking",
                "--profile-directory=Default",
            ],
            ignore_default_args=["--enable-automation", "--enable-blink-features=IdleDetection"],
            viewport={"width": 1280, "height": 800},
            color_scheme="dark"
        )
        
        await context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        # Add the imported cookies just to be absolutely sure
        cookie_file = "sora_tool/output/grok_grok_1_cookies.json"
        if os.path.exists(cookie_file):
            print(f"Loading cookies from {cookie_file}")
            with open(cookie_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                await context.add_cookies(data.get('cookies', []))
        
        page = context.pages[0] if context.pages else await context.new_page()
        await Stealth().apply_stealth_async(page)
        
        print("Navigating to https://grok.com/imagine...")
        await page.goto("https://grok.com/imagine")
        
        try:
            print("Checking for Cloudflare Turnstile...")
            box_element = await page.wait_for_selector('input[name="cf-turnstile-response"]', state='attached', timeout=15000)
            if box_element:
                print("Found Turnstile! Waiting 2 seconds then clicking...")
                await asyncio.sleep(2)
                parent = await box_element.evaluate_handle('el => el.parentElement.parentElement.parentElement')
                box = await parent.bounding_box()
                if box:
                    click_x = box['x'] + 30
                    click_y = box['y'] + box['height'] / 2
                    await page.mouse.move(click_x, click_y, steps=10)
                    await page.mouse.click(click_x, click_y)
                    print(f"Clicked Turnstile at {click_x}, {click_y}")
                else:
                    print("Could not get bounding box of Turnstile container.")
        except Exception as e:
            print("No Turnstile frame found or error:", type(e).__name__)

        print("Waiting 15 seconds for page to load completely...")
        await asyncio.sleep(15)
        
        html = await page.content()
        await page.screenshot(path="grok_screenshot.png")
        output_html = "grok_sample.html"
        with open(output_html, "w", encoding="utf-8") as f:
            f.write(html)
            
        print(f"Great! HTML saved to {output_html}")
        await context.close()

if __name__ == "__main__":
    asyncio.run(run())

import asyncio
from playwright.async_api import async_playwright
import re

async def main():
    user_data_dir = r"C:\Users\thanh\AppData\Local\SoraTool\Profile_Grok_1"
    
    async with async_playwright() as p:
        try:
            context = await p.chromium.launch_persistent_context(
                user_data_dir,
                channel="chrome",
                headless=False,
                args=["--disable-blink-features=AutomationControlled"]
            )
            
            page = context.pages[0] if context.pages else await context.new_page()
            await page.bring_to_front()
            await page.goto("https://grok.com/imagine", wait_until="domcontentloaded")
            await asyncio.sleep(10)
            
            # Print all video tags
            videos = await page.locator("video").element_handles()
            print(f"Found {len(videos)} videos:")
            for v in videos:
                src = await v.get_attribute("src")
                print("Video src:", src)
                
            # Print all image tags to check if it's image generation
            images = await page.locator("img").element_handles()
            print(f"Found {len(images)} images")
            
            await context.close()
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())

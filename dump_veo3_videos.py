import asyncio
import os
from playwright.async_api import async_playwright

async def dump_dom():
    user_data_dir = os.path.join(os.environ.get("LOCALAPPDATA", r"C:\Users\thanh\AppData\Local"), "SoraTool", "Profile_Veo3_1")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe", # use system chrome
            headless=False,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"]
        )
        page = await browser.new_page()
        
        url = "https://labs.google/fx/vi/tools/flow/project/f834a957-9944-4e58-bcc0-c6cebe9945b4"
        print(f"Going to {url}...")
        await page.goto(url, timeout=60000)
        await page.wait_for_load_state("networkidle")
        await page.wait_for_timeout(5000)
        
        print("Dumping all videos on the page...")
        video_els = await page.query_selector_all('video')
        for i, v in enumerate(video_els):
            src = await v.get_attribute('src')
            parent = await v.evaluate_handle('el => el.parentElement')
            parent_html = ''
            if parent:
                parent_html = await parent.evaluate('el => el.outerHTML')
            print(f"--- Video {i} ---")
            print(f"SRC: {src}")
            print(f"Parent HTML: {parent_html[:300]}...\n")
            
        print("Dumping all anchor tags with href...")
        a_els = await page.query_selector_all('a[href]')
        for i, a in enumerate(a_els[:15]):
            href = await a.get_attribute('href')
            print(f"A Tag: {href}")
            
        html = await page.content()
        with open("veo3_dom_dump.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("\nSaved full DOM to veo3_dom_dump.html")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(dump_dom())

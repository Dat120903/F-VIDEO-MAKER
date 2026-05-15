import asyncio
import json
import os
from pathlib import Path
from playwright.async_api import async_playwright

COOKIE_FILE = Path("auth") / "sora_1_cookies.json"
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

async def main():
    print("=" * 60)
    print("RECORDING SORA BROWSER SESSION")
    print("=" * 60)
    
    with open(COOKIE_FILE, 'r', encoding='utf-8') as f:
        storage_state = json.load(f)
        
    pw = await async_playwright().start()
    browser = await pw.chromium.launch(headless=False, slow_mo=500)
    
    context = await browser.new_context(
        storage_state=storage_state, 
        viewport={'width': 1280, 'height': 800},
        record_video_dir=str(OUTPUT_DIR),
        record_video_size={"width": 1280, "height": 800}
    )
    page = await context.new_page()
    
    print("[1] Navigating to Sora drafts...")
    await page.goto("https://sora.chatgpt.com/drafts", wait_until="domcontentloaded")
    
    # Wait for the grid to appear
    await asyncio.sleep(8)
    
    print("[2] Finding the first video card in the grid...")
    # Find the main grid
    first_card = await page.evaluate_handle('''() => {
        const grids = Array.from(document.querySelectorAll('*')).filter(el => {
            const style = window.getComputedStyle(el);
            return style.display === 'grid' && el.children.length > 2;
        });
        const targetGrid = grids.reduce((max, el) => el.children.length > (max ? max.children.length : 0) ? el : max, null);
        if (!targetGrid || targetGrid.children.length === 0) return null;
        
        // Find the first child that is large enough
        return Array.from(targetGrid.children).find(el => el.getBoundingClientRect().height > 100);
    }''')
    
    if not first_card:
        print("❌ No video cards found in the grid.")
        await context.close()
        await browser.close()
        await pw.stop()
        return
        
    print("Clicking the absolute first card in the UI...")
    await first_card.click()
    
    print("[3] Waiting for video page/modal to load...")
    await asyncio.sleep(5)
    
    print("[4] Extracting raw video URL...")
    video_src = await page.evaluate('''() => {
        const v = document.querySelector('video');
        return v ? (v.src || v.currentSrc) : null;
    }''')
    
    if not video_src:
        print("❌ Could not find video source on page.")
        await page.screenshot(path=str(OUTPUT_DIR / "debug_modal.png"))
    else:
        print(f"✅ Found Video URL: {video_src[:80]}...")
        
        import urllib.request
        mp4_path = OUTPUT_DIR / "sora_downloaded.mp4"
        print(f"[5] Downloading to {mp4_path}...")
        try:
            req = urllib.request.Request(video_src, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response, open(mp4_path, 'wb') as out_file:
                out_file.write(response.read())
            print(f"✅ Download success! Size: {os.path.getsize(mp4_path) / (1024*1024):.1f} MB")
        except Exception as e:
            print(f"❌ Download failed: {e}")
    
    await asyncio.sleep(3)
    
    print("[6] Saving browser recording...")
    await context.close() 
    await browser.close()
    await pw.stop()
    
    webm_files = list(OUTPUT_DIR.glob("*.webm"))
    if webm_files:
        latest = max(webm_files, key=os.path.getctime)
        print(f"\n🎬 BROWSER RECORDING SAVED TO: {latest.absolute()}")
    
    print("Done.")

if __name__ == "__main__":
    asyncio.run(main())

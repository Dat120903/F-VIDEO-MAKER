"""
Quick test: Download a video directly from the Sora CDN URL.
"""
import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from playwright.async_api import async_playwright

COOKIE_FILE = Path(__file__).parent / "auth" / "sora_1_cookies.json"
OUTPUT_DIR = Path(__file__).parent / "test_output"
OUTPUT_DIR.mkdir(exist_ok=True)

async def main():
    with open(COOKIE_FILE, 'r', encoding='utf-8') as f:
        storage_state = json.load(f)
    
    pw = await async_playwright().start()
    browser = await pw.chromium.launch(headless=False)
    context = await browser.new_context(storage_state=storage_state)
    page = await context.new_page()
    
    # Navigate to drafts
    print("[1] Navigate to /drafts...", flush=True)
    await page.goto("https://sora.chatgpt.com/drafts", wait_until="domcontentloaded")
    await asyncio.sleep(5)
    
    # Extract the full video src URL from the first card
    print("[2] Extracting video URL from first card...", flush=True)
    result = await page.evaluate('''() => {
        const card = document.querySelector('a[href*="/d/gen_"]');
        if (!card) return { error: "No card found" };
        const video = card.querySelector('video');
        if (!video) return { error: "No video element", cardHTML: card.innerHTML.substring(0, 200) };
        return {
            src: video.src || '',
            currentSrc: video.currentSrc || '',
            href: card.getAttribute('href'),
        };
    }''')
    
    print(f"Result: {json.dumps(result, indent=2)}", flush=True)
    
    video_url = result.get('src') or result.get('currentSrc')
    if not video_url:
        print("ERROR: No video URL found!", flush=True)
        await browser.close()
        await pw.stop()
        return
    
    print(f"\n[3] Video URL (first 100 chars): {video_url[:100]}...", flush=True)
    print(f"    Full URL length: {len(video_url)} chars", flush=True)
    
    # Download via urllib
    output_path = str(OUTPUT_DIR / "test_video.mp4")
    print(f"[4] Downloading to {output_path}...", flush=True)
    
    try:
        import urllib.request
        urllib.request.urlretrieve(video_url, output_path)
        file_size = os.path.getsize(output_path)
        print(f"✅ Download SUCCESS! File size: {file_size:,} bytes ({file_size/1024/1024:.1f} MB)", flush=True)
    except Exception as e:
        print(f"❌ urllib failed: {e}", flush=True)
        
        # Try with aiohttp
        try:
            import aiohttp
            print("[4b] Trying aiohttp...", flush=True)
            async with aiohttp.ClientSession() as session:
                async with session.get(video_url) as resp:
                    print(f"    HTTP Status: {resp.status}", flush=True)
                    if resp.status == 200:
                        with open(output_path, 'wb') as f:
                            f.write(await resp.read())
                        file_size = os.path.getsize(output_path)
                        print(f"✅ Download SUCCESS! File size: {file_size:,} bytes ({file_size/1024/1024:.1f} MB)", flush=True)
                    else:
                        print(f"❌ HTTP {resp.status}", flush=True)
        except Exception as e2:
            print(f"❌ aiohttp also failed: {e2}", flush=True)
    
    await browser.close()
    await pw.stop()
    print("\nDone!", flush=True)


if __name__ == "__main__":
    asyncio.run(main())

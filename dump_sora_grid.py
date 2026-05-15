import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright

COOKIE_FILE = Path(__file__).parent / "auth" / "sora_1_cookies.json"

async def main():
    print("=" * 60)
    print("DUMPING SORA CARDS (Size-based)")
    print("=" * 60)
    
    with open(COOKIE_FILE, 'r', encoding='utf-8') as f:
        storage_state = json.load(f)
        
    pw = await async_playwright().start()
    browser = await pw.chromium.launch(headless=False)
    context = await browser.new_context(storage_state=storage_state, viewport={'width': 1280, 'height': 800})
    page = await context.new_page()
    
    print("[1] Navigating to drafts page...")
    await page.goto("https://sora.chatgpt.com/drafts", wait_until="domcontentloaded")
    await asyncio.sleep(8)
    
    print("[2] Taking screenshot...")
    await page.screenshot(path="sora_debug_playwright.png")
    print("Saved to sora_debug_playwright.png")
    
    print("[3] Dumping large elements...")
    
    dump = await page.evaluate('''() => {
        // Find all elements
        const all = Array.from(document.querySelectorAll('*'));
        
        // Filter for elements that are likely cards (around 150x250 or larger)
        // But we only want the ROOT cards, not their children.
        // We can do this by finding elements that have a specific aspect ratio or size,
        // and filtering out those whose parent is also in the list.
        
        let largeEls = all.filter(el => {
            const rect = el.getBoundingClientRect();
            return rect.width > 150 && rect.width < 400 && rect.height > 200 && rect.height < 600;
        });
        
        // Remove children if parent is already in the list
        largeEls = largeEls.filter(el => {
            let parent = el.parentElement;
            while (parent) {
                if (largeEls.includes(parent)) return false;
                parent = parent.parentElement;
            }
            return true;
        });
        
        // Sort by position on screen (top to bottom, left to right)
        largeEls.sort((a, b) => {
            const rA = a.getBoundingClientRect();
            const rB = b.getBoundingClientRect();
            if (Math.abs(rA.top - rB.top) > 50) return rA.top - rB.top;
            return rA.left - rB.left;
        });
        
        return largeEls.slice(0, 8).map((el, idx) => {
            const tagName = el.tagName.toLowerCase();
            const href = el.getAttribute('href') || (el.querySelector('a') ? el.querySelector('a').getAttribute('href') : null);
            const html = el.innerHTML;
            
            const hasSpinner = html.includes('stroke-dasharray') || html.includes('animate-spin') || html.includes('spinner') || html.includes('<animate ');
            const hasVideo = !!el.querySelector('video');
            const hasImg = !!el.querySelector('img');
            
            const text = el.innerText.trim().replace(/\\n/g, ' ').substring(0, 100);
            
            return {
                idx,
                tagName: tagName,
                href: href,
                hasSpinner: hasSpinner,
                hasVideo: hasVideo,
                hasImg: hasImg,
                text: text,
                html: html.substring(0, 300)
            };
        });
    }''')
    
    print("\n--- FIRST 8 CARDS DUMP ---")
    for item in dump:
        print(f"\nItem {item['idx']}: <{item['tagName']}> | Href: {item['href']}")
        print(f"  hasSpinner={item.get('hasSpinner')} | hasVideo={item.get('hasVideo')} | hasImg={item.get('hasImg')}")
        print(f"  Text: {item.get('text')}")
        # print(f"  HTML: {item.get('html')}...")
        
    await browser.close()
    await pw.stop()
    print("\nDone.")

if __name__ == "__main__":
    asyncio.run(main())

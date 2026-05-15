import asyncio
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        # Connect to existing browser using CDP
        browser = await p.chromium.connect_over_cdp("http://localhost:9222")
        contexts = browser.contexts
        if not contexts:
            print("No contexts found!")
            return
            
        page = None
        for ctx in contexts:
            for p in ctx.pages:
                if "sora.chatgpt.com/drafts" in p.url:
                    page = p
                    break
            if page: break
            
        if not page:
            print("No drafts page found!")
            return
            
        print(f"Connected to: {page.url}")
        
        # Get all video cards data
        cards_data = await page.evaluate('''() => {
            const results = [];
            const cards = document.querySelectorAll('a[href*="/d/gen_"]');
            
            cards.forEach((card, index) => {
                // Try to get text/prompt
                const textEl = card.querySelector('p, span, div.text-sm');
                let prompt = "";
                if (textEl) {
                    prompt = textEl.innerText;
                }
                
                // Get video URL if already loaded
                const videoEl = card.querySelector('video');
                let vid_src = videoEl ? videoEl.src : "";
                
                results.push({
                    index: index,
                    href: card.href,
                    promptText: prompt.substring(0, 50),
                    hasVideo: !!videoEl,
                    videoSrc: vid_src
                });
            });
            return results;
        }''')
        
        for c in cards_data:
            print(f"[{c['index']}] href: {c['href']}")
            print(f"     prompt: {c['promptText']}")
            print(f"     src: {c['videoSrc']}")
            print("---")
            
        await browser.close()

asyncio.run(run())

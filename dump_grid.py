import asyncio
from playwright.async_api import async_playwright
import json

async def main():
    try:
        async with async_playwright() as p:
            browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            context = browser.contexts[0]
            page = context.pages[0]

            grid_html = await page.evaluate('''() => {
                const videoLinks = Array.from(document.querySelectorAll('a[href*="/g/"]'));
                let targetGrid = null;
                if (videoLinks.length > 0) {
                    let current = videoLinks[0].parentElement;
                    while (current && current !== document.body) {
                        if (current.querySelectorAll('a[href*="/g/"]').length > 1 || current.children.length > 2) {
                             targetGrid = current;
                             break;
                        }
                        current = current.parentElement;
                    }
                }
                if (!targetGrid) {
                    const grids = Array.from(document.querySelectorAll('*')).filter(el => {
                        const style = window.getComputedStyle(el);
                        return (style.display === 'grid' || style.display === 'flex') && el.children.length >= 1;
                    });
                    targetGrid = grids.reduce((max, el) => el.children.length > (max ? max.children.length : 0) ? el : max, null);
                }
                
                if (!targetGrid) return "NO GRID";
                
                const cards = Array.from(targetGrid.children).slice(0, 3);
                return cards.map(c => {
                   return {
                       html: c.outerHTML.substring(0, 1000),
                       text: c.innerText
                   };
                });
            }''')

            with open("test_dump.json", "w", encoding="utf-8") as f:
                json.dump(grid_html, f, ensure_ascii=False, indent=2)
            print("DONE")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())

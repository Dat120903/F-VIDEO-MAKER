import asyncio
from playwright.async_api import async_playwright

async def main():
    try:
        async with async_playwright() as p:
            browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            context = browser.contexts[0]
            page = context.pages[0]

            html = await page.evaluate('''() => {
                // Find all text that says "NEW" or "Pending" or the prompt text
                const allElements = document.querySelectorAll('*');
                let card = null;
                for (let el of allElements) {
                    if (el.innerText && el.innerText.includes("cô gái đi bộ") && el.innerText.includes("NEW")) {
                        card = el;
                        break;
                    }
                    if (el.innerText && el.innerText.includes("NEW") && el.innerText.includes("15s")) {
                        card = el;
                        break;
                    }
                }
                
                if (card) {
                    // Try to go up to find the grid container
                    let current = card;
                    for(let i=0; i<3; i++) {
                        if(current.parentElement) current = current.parentElement;
                    }
                    return current.outerHTML.substring(0, 5000);
                }
                return document.body.innerHTML.substring(0, 5000);
            }''')

            with open("real_grid_dump.html", "w", encoding="utf-8") as f:
                f.write(html)
            print("Successfully dumped real grid / body.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())

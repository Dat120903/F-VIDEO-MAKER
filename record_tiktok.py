import asyncio
import json
import traceback
from camoufox.async_api import AsyncCamoufox

async def record():
    path = r"C:\Users\thanh\.sora_tool\auth\tiktok_1_cookies.json"
    try:
        with open(path, 'r', encoding='utf-8') as f:
            state = json.load(f)
            
        print("[*] Opening browser for you to perform actions...")
        camoufox = AsyncCamoufox(headless=False)
        async with camoufox as browser:
            context = await browser.new_context(storage_state=state)
            page = await context.new_page()
            
            # Gắn chíp nghe lén vào sự kiện click
            page.on("console", lambda msg: print(f"{msg.text}") if "RECORD_CLICK" in msg.text else None)
            
            script = """
            document.addEventListener('click', (e) => {
                let el = e.target;
                let path = [];
                let step = 0;
                while(el && el.nodeType === Node.ELEMENT_NODE && step < 3) {
                    let identifier = el.tagName.toLowerCase();
                    if (el.id) identifier += '#' + el.id;
                    if (el.className && typeof el.className === 'string') {
                        let classes = el.className.split(' ').filter(c => c).join('.');
                        if (classes) identifier += '.' + classes;
                    }
                    if (el.getAttribute('data-e2e')) {
                        identifier += '[data-e2e="' + el.getAttribute('data-e2e') + '"]';
                    }
                    let push_text = identifier;
                    if (el.innerText) {
                         push_text += " (Text: " + el.innerText.substring(0,30).replace(/\\n/g, '') + ")";
                    }
                    path.push(push_text);
                    el = el.parentNode;
                    step++;
                }
                console.log("[USER CLICKED]: " + path.join(' <-- '));
            }, true);
            """
            await page.add_init_script(script)
            
            print("[*] Navigating to Upload page...")
            await page.goto("https://www.tiktok.com/creator-center/upload?lang=en", timeout=60000)
            
            print("==================================================")
            print("[ACTIVE] ACTION RECORDING ACTIVATED!")
            print("The browser will remain open for 20 minutes.")
            print("Please perform your upload manually, I will record the exact DOM paths!")
            print("==================================================")
            await asyncio.sleep(1200)
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(record())

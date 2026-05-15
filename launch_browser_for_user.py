import asyncio
import os
import sys
from playwright.async_api import async_playwright

# FileLogger hijack to avoid Windows pipe crash
class FileLogger:
    def __init__(self, filename):
        self.terminal = open(filename, 'w', encoding='utf-8')
    def write(self, message):
        try: self.terminal.write(message); self.terminal.flush()
        except: pass
    def flush(self):
        try: self.terminal.flush()
        except: pass
    def isatty(self): return False

sys.stdout = FileLogger("launch_log.txt")
sys.stderr = sys.stdout

USER_DATA_DIR = os.path.join(os.getcwd(), "sora_tool", "chrome_data")

async def launch_debug_browser():
    print(f"Launching Chrome with User Data: {USER_DATA_DIR}")
    async with async_playwright() as p:
        # Launch persistent context with remote debugging
        # We use a custom user data dir to save sessions
        browser = await p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            headless=False,
            args=[
                "--remote-debugging-port=9222",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-blink-features=AutomationControlled" 
            ]
        )
        
        page = browser.pages[0]
        await page.goto("https://labs.google/fx/tools/flow")
        
        print("BROWSER READY on port 9222")
        print("Please log in and navigate to the creation interface.")
        print("Do NOT close this terminal window.")
        
        # Keep alive forever until manually killed
        await asyncio.Future()

if __name__ == "__main__":
    try:
        asyncio.run(launch_debug_browser())
    except KeyboardInterrupt:
        print("Closing browser...")

"""
Test: Import the actual _configure_settings from SoraPlaywrightClient and run it.
Logs everything to a file for clean output.
"""
import asyncio
import json
import os
import sys
import io

# Force UTF-8 output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, r"c:\Users\thanh\AIVideo")

from sora_tool.core.sora_playwright_client import SoraPlaywrightClient

COOKIE_FILE = r"c:\Users\thanh\AIVideo\auth\sora_1_cookies.json"
LOG_FILE = r"c:\Users\thanh\AIVideo\settings_test_log.txt"

async def main():
    log = open(LOG_FILE, "w", encoding="utf-8")
    
    def log_print(msg):
        print(msg, flush=True)
        log.write(msg + "\n")
        log.flush()
    
    client = SoraPlaywrightClient()
    
    log_print("[1] Launching browser...")
    await client._launch_browser(COOKIE_FILE)
    log_print("[1] Done!")
    
    log_print("[2] Navigating to /drafts...")
    await client._goto_explore()
    log_print("[2] Done!")
    
    log_print("[3] Running _configure_settings(duration='5s', aspect_ratio='landscape', outputs_count=2)...")
    await client._configure_settings(duration="5s", aspect_ratio="landscape", outputs_count=2)
    log_print("[3] Done!")
    
    log_print("[4] Keeping browser open for 15s for visual inspection...")
    await asyncio.sleep(15)
    
    await client._close_browser()
    log.close()
    
    print(f"\n=== Log saved to {LOG_FILE} ===", flush=True)

if __name__ == "__main__":
    asyncio.run(main())

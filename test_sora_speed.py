"""
Test script to measure Sora page load speed with existing cookies.
Measures time from browser launch to prompt input ready.
"""
import asyncio
import time
import sys
import os

sys.path.insert(0, r'C:\Users\thanh\AIVideo')

from sora_tool.core.sora_playwright_client import SoraPlaywrightClient

async def test_speed():
    client = SoraPlaywrightClient(headless=False, slow_mo=0)
    
    cookie_path = r"C:\Users\thanh\AIVideo\auth\sora_1_cookies.json"
    
    print("=" * 60)
    print("TEST: Do thoi gian tu launch browser den prompt san sang")
    print("=" * 60)
    
    # Step 1: Launch browser
    t0 = time.time()
    print(f"\n[T+0.0s] Launching browser...")
    await client._launch_browser(cookie_path)
    t1 = time.time()
    print(f"[T+{t1-t0:.1f}s] Browser launched!")
    
    # Step 2: Navigate to explore 
    print(f"\n[T+{t1-t0:.1f}s] Navigating to Sora /drafts...")
    await client._goto_explore()
    t2 = time.time()
    print(f"[T+{t2-t0:.1f}s] Prompt input READY!")
    
    print("\n" + "=" * 60)
    print(f"RESULTS:")
    print(f"  Browser launch:     {t1-t0:.1f}s")
    print(f"  Page load + ready:  {t2-t1:.1f}s")
    print(f"  TOTAL:              {t2-t0:.1f}s")
    print("=" * 60)
    
    # Keep browser visible for 5s so user can inspect
    print("\nGiu browser 5s de xem...")
    await asyncio.sleep(5)
    
    # Close 
    await client._close_browser()
    print("Done!")

if __name__ == "__main__":
    asyncio.run(test_speed())


import asyncio
import os
import sys
import traceback

# Ensure path to sora_tool is in sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from sora_tool.core.veo3_playwright_client import Veo3PlaywrightClient

async def run_verification():
    print("=== STARTING VERIFICATION ===", flush=True)
    
    try:
        print("[1] Initializing Veo3 Client...", flush=True)
        client = Veo3PlaywrightClient(headless=False)
        
        print("[2] Connecting/Launching Browser...", flush=True)
        # Pass None instead of "dummy_path" to avoid file check warnings/errors
        await client.initialize_async(None)
        
        print("[3] Checking Page...", flush=True)
        if not client._page:
            print("ERROR: client._page is None!", flush=True)
            return

        print("[4] Navigating to Flow...", flush=True)
        await client._goto_flow()
        
        print("[5] Filling prompt...", flush=True)
        await client._fill_prompt("Test prompt for UI verification")
        
        print("[6] Testing Selection Logic: Landscape, 5s, 4 outputs...", flush=True)
        await client._configure_settings(orientation="landscape", duration="5", outputs=4)
        print("Selection logic executed successfully.", flush=True)
        
        # Take screenshot
        print("[7] Taking screenshot...", flush=True)
        screenshot_path = os.path.abspath("verify_veo3_selection.png")
        await client._page.screenshot(path=screenshot_path)
        print(f"Screenshot saved to: {screenshot_path}", flush=True)
        
    except Exception as e:
        print(f"CRITICAL ERROR during verification steps: {e}", flush=True)
        traceback.print_exc()

    print("=== VERIFICATION FINISHED ===", flush=True)

if __name__ == "__main__":
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(run_verification())
    except Exception as e:
        print(f"MAIN LOOP ERROR: {e}", flush=True)
        traceback.print_exc()

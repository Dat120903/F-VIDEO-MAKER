import asyncio
import os
import sys
from pathlib import Path

# Redirect output to file to avoid Windows Pipe errors in agent environment
log_file = open('debug_log_v2.txt', 'w', encoding='utf-8')
sys.stdout = log_file
sys.stderr = log_file

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sora_tool.core.veo3_playwright_client import Veo3PlaywrightClient
from sora_tool.core.config import config

async def debug_flow():
    print("=== STARTING AUTONOMOUS DEBUGGING ===")
    
    # 1. Initialize Client
    client = Veo3PlaywrightClient(headless=False)
    
    try:
        print("[1] Initializing Browser...")
        await client.initialize_async()
        
        # 2. Test Navigation & New Project
        print("\n[2] Testing Navigation to Flow...")
        await client._goto_flow()
        print(">> Navigation Success!")
        
        # 3. Test Prompt Entry
        print("\n[3] Testing Prompt Entry...")
        test_prompt = "A futuristic city with flying cars, cyberpunk style, 8k resolution"
        await client._fill_prompt(test_prompt)
        
        # Verify prompt value
        val = await client._page.locator('textarea').input_value()
        print(f">> Prompt value in textarea: '{val}'")
        if test_prompt not in val:
            print("!! ERROR: Prompt mismatch!")
        else:
            print(">> Prompt Entry Success!")
            
        # 4. Test Settings (Mock)
        print("\n[4] Testing Settings Configuration...")
        await client._configure_settings(orientation="landscape", duration="10s", outputs=1)
        print(">> Settings Success")
        
        # 5. Test Generate Click (Dry Run - won't actually wait for video if we don't want to burn credits, but user wants it fixed)
        # We will try to click.
        print("\n[5] Testing Generate Click...")
        # We will create a dummy job ID
        client._current_job_id = "debug_job_123"
        result = await client._click_generate()
        print(f">> Click Result: {result}")
        
        print("\n=== DEBUGGING COMPLETE: SUCCESS ===")
        
    except Exception as e:
        print(f"\n!! CRITICAL FAILURE !!: {e}")
        import traceback
        traceback.print_exc()
        
        # Try to capture screenshot
        try:
             await client._page.screenshot(path="debug_failure.png")
             print("Saved debug_failure.png")
        except: pass
        
    finally:
        # Don't close browser so I can inspect if needed, or user can see
        # await client.close()
        pass

if __name__ == "__main__":
    asyncio.run(debug_flow())

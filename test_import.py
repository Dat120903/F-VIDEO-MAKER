
import sys
import os
import traceback

sys.path.append(os.getcwd())

print("Testing import...")
try:
    from sora_tool.core.veo3_playwright_client import Veo3PlaywrightClient
    print("Import SUCCESS")
    
    print("Testing instantiation...")
    client = Veo3PlaywrightClient()
    print("Instantiation SUCCESS")
except Exception as e:
    print(f"FAILED: {e}")
    traceback.print_exc()

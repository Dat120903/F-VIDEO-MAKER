"""
End-to-end test script to verify '2 videos' settings and new polling logic.
"""

import asyncio
import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from sora_tool.core.sora_playwright_client import SoraPlaywrightClient
from sora_tool.core.auth_store import auth_store

# Just use a dict or dummy object if GenerationJob is not found
class DummyJob:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)
    def __getitem__(self, key):
        return self.__dict__.get(key)
    def get(self, key, default=None):
        return self.__dict__.get(key, default)

async def main():
    print("="*60)
    print("STARTING E2E TEST: 2 VIDEOS & POLLING")
    print("="*60)
    
    # Init client
    client = SoraPlaywrightClient()
    
    job = DummyJob(
        id="test_job_123",
        prompt="beautiful cinematic drone shot of a tropical waterfall, lush green jungle, sunlight shining through mist",
        duration="5s",
        aspect_ratio="landscape",
        outputs_count=2, # Testing the 2 videos fix
        status="running"
    )
    
    print(f"Submitting job: {job.prompt[:50]}...")
    
    try:
        # 1. Start generation
        cookie_path = r"c:\Users\thanh\AIVideo\auth\sora_1_cookies.json"
        result_id = await client._create_video_async(
            prompt=job.prompt,
            cookie_path=cookie_path,
            duration=job.duration,
            aspect_ratio=job.aspect_ratio,
            outputs_count=job.outputs_count,
            job_id=job.id
        )
        
        if not result_id:
            print(f"FAILED to start generation")
            return
            
        print(f"SUCCESS! Generation started. ID: {result_id}")
        
        # 2. Poll for status
        for i in range(30):
            print(f"\n--- Polling Attempt {i+1} ---")
            poll_res = await client._poll_status_async(
                video_id=result_id, 
                target_count=job.outputs_count,
                prompt_text=job.prompt
            )
            
            status = poll_res.get("status")
            progress = poll_res.get("progress", 0)
            
            print(f"Poll Result: Status={status}, Progress={progress}%")
            
            if status == "completed":
                print(f"\n✅ GENERATION COMPLETE! Videos: {poll_res.get('video_urls')}")
                break
            elif status == "failed":
                print(f"\n❌ GENERATION FAILED! Error: {poll_res.get('error')}")
                break
                
            await asyncio.sleep(10)
    finally:
        await client._close_browser()

if __name__ == "__main__":
    asyncio.run(main())

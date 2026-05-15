import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from sora_tool.core.grok_playwright_client import GrokPlaywrightClient
import time
import asyncio

async def test():
    # Headless = False để giả lập môi trường người dùng giống trên MainWindow.
    client = GrokPlaywrightClient(headless=False)
    try:
        print("Testing create_video...")
        job_id = await client._create_video_async(
            cookie_path="auth/grok_4_cookies.json",
            prompt="A majestic lion roaring on a mountain top, 8k resolution, photorealistic",
            aspect_ratio="9:16"
        )
        print(f"Created job: {job_id}")
        
        print("Polling status...")
        while True:
            status = await client.poll_status_async(video_id=job_id)
            print(f"Status: {status}")
            
            if status.get("status") in ["COMPLETED", "FAILED"]:
                break
            await asyncio.sleep(5)
            
        if status.get("status") == "COMPLETED":
            urls = status.get("video_urls", [])
            print(f"Got URLs: {urls}")
            os.makedirs("output", exist_ok=True)
            await client.download_video_async(urls, "output/test_grok_video.mp4")
    finally:
        await client.close_async()

if __name__ == "__main__":
    asyncio.run(test())

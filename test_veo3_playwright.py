"""
Test Veo3 Playwright Client
Dùng browser tự động để tạo video
"""

import asyncio
import sys
sys.path.insert(0, 'sora_tool')

from core.veo3_playwright_client import Veo3PlaywrightClient

async def test_veo3_playwright():
    print("=" * 50)
    print("TEST VEO3 PLAYWRIGHT CLIENT")
    print("=" * 50)
    
    client = Veo3PlaywrightClient()
    
    try:
        # Initialize (connects to Chrome)
        print("\n[1] Initializing client...")
        await client.initialize("")
        print("Client initialized!")
        
        # Create video
        print("\n[2] Creating video...")
        result = await client.create_video(
            cookie_path="",
            prompt="A dog running on the beach at sunset",
            orientation="landscape",
            duration="5"
        )
        
        print(f"Result: {result}")
        
        if result.get("status") == "CREATING":
            generation_id = result.get("generation_id")
            print(f"\n[3] Polling status for: {generation_id}")
            
            # Poll for completion
            for i in range(60):  # 5 minutes max
                await asyncio.sleep(5)
                status = await client.poll_status(generation_id)
                print(f"  Progress: {status}")
                
                if status.get("status") == "COMPLETED":
                    video_url = status.get("video_url")
                    if video_url:
                        print(f"\n[4] Downloading video...")
                        await client.download_video(video_url, "output/test_veo3.mp4")
                        print("Done!")
                    break
                elif status.get("status") == "FAILED":
                    print(f"ERROR: {status.get('error')}")
                    break
        
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(test_veo3_playwright())

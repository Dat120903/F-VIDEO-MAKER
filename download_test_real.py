import asyncio
import sys
import os
from pathlib import Path

# Add tool root to Python path
tool_root = Path(__file__).parent / "sora_tool"
sys.path.insert(0, str(tool_root))

from core.sora_playwright_client import SoraPlaywrightClient

async def main():
    print("=" * 60)
    print("TESTING SORA DOWNLOAD (First 2 Videos)")
    print("=" * 60)
    
    # Initialize client
    client = SoraPlaywrightClient()
    
    # Create temp dir for Playwright user data
    temp_dir = Path("sora_tool") / "temp_browser"
    temp_dir.mkdir(exist_ok=True)
    
    # The cookie file we will use (from the user's auth folder)
    cookie_path = str(Path("auth") / "sora_1_cookies.json")
    
    print(f"[1] Launching browser with cookies from: {cookie_path}")
    client.cookie_path = cookie_path
    success = await client._launch_browser()
    
    if not success:
        print("❌ Failed to launch browser or load cookies. Please check cookies.")
        return
        
    print("[2] Browser launched. Navigating to drafts page and polling for 2 videos...")
    
    # First we need to get to the explore/drafts page so the browser is correctly positioned
    await client._page.goto("https://sora.chatgpt.com/drafts", wait_until="domcontentloaded")
    await asyncio.sleep(3)
    
    # We poll for the status of the top 2 videos
    # This will use the NEW logic we just wrote
    result = await client._poll_status_async(target_count=2)
    
    print("\n" + "-"*40)
    print("--- POLL RESULT ---")
    print(f"Status: {result.get('status')}")
    print(f"Progress: {result.get('progress')}%")
    
    if 'error' in result:
        print(f"Error: {result['error']}")
        
    if 'warning' in result:
        print(f"Warning: {result['warning']}")
        
    urls_to_download = result.get('video_urls', [])
    print(f"\nFound {len(urls_to_download)} ready URLs:")
    for i, url in enumerate(urls_to_download):
        print(f"  {i+1}. {url[:80]}...")
        
    if not urls_to_download:
        print("❌ No videos are ready yet. Wait for them to finish rendering.")
        await client.close_async()
        return
        
    # Now that we have the URLs, let's download them
    print("\n[3] Proceeding to download phase via client._download_video()...")
    
    # Create output directory
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    # Use the client's download method
    output_path_base = str(output_dir / "sora_test_video.mp4")
    
    print(f"Downloading {len(urls_to_download)} videos to {output_dir}...")
    
    try:
        # The download_video method takes a list of URLs and downloads them
        downloaded_paths = await client._download_video(job_or_urls=urls_to_download, output_path=output_path_base)
        
        print("\n✅ DOWNLOAD COMPLETE!")
        
        if not downloaded_paths:
            print("❌ Download paths returned empty.")
        else:
            # If it's a single path it returns string, if multiple it returns list
            if isinstance(downloaded_paths, str):
                paths = [downloaded_paths]
            else:
                paths = downloaded_paths
                
            for path in paths:
                if os.path.exists(path):
                    size_mb = os.path.getsize(path) / (1024 * 1024)
                    print(f"  - Saved successfully to: {path} ({size_mb:.2f} MB)")
                else:
                    print(f"  - ❌ Path returned but file missing: {path}")
            
    except Exception as e:
        print(f"❌ Download failed: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        print("\n[4] Closing browser...")
        await client.close_async()
        print("Done.")

if __name__ == "__main__":
    asyncio.run(main())

"""
Full end-to-end Sora test: Launch -> Prompt -> Settings -> Generate -> Wait -> Download
"""
import sys
import os
import time

sys.path.insert(0, r'C:\Users\thanh\AIVideo')

from sora_tool.core.sora_playwright_client import SoraPlaywrightClient

def main():
    client = SoraPlaywrightClient(headless=False, slow_mo=30)
    
    cookie_path = r"C:\Users\thanh\AIVideo\auth\sora_1_cookies.json"
    prompt = "A golden retriever running through a sunlit meadow with butterflies flying around, cinematic slow motion, warm colors"
    
    print("=" * 60)
    print("FULL SORA E2E TEST")
    print("=" * 60)
    
    t_start = time.time()
    
    # Step 1: Create video (launch browser + fill prompt + settings + generate)
    print(f"\n[{time.time()-t_start:.1f}s] Creating video...")
    try:
        gen_id = client.create_video(
            account_cookie=cookie_path,
            prompt=prompt,
            aspect_ratio="landscape",   # 16:9
            duration="10s",
            outputs_count=1
        )
        print(f"\n[{time.time()-t_start:.1f}s] Video creation started! Gen ID: {gen_id}")
    except Exception as e:
        print(f"\n[ERROR] create_video failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 2: Poll status until complete (max 5 minutes)
    print(f"\n[{time.time()-t_start:.1f}s] Polling status...")
    max_polls = 60  # 60 * 5s = 5 minutes
    for i in range(max_polls):
        try:
            status = client.poll_status(gen_id, target_count=1)
            progress = status.get("progress", 0)
            state = status.get("status", "unknown")
            video_urls = status.get("video_urls", [])
            
            print(f"  [{time.time()-t_start:.1f}s] Poll #{i+1}: status={state}, progress={progress}%, videos={len(video_urls)}")
            
            if state.lower() in ["completed", "done"]:
                print(f"\n[{time.time()-t_start:.1f}s] VIDEO COMPLETED!")
                break
            elif state.lower() in ["failed", "error"]:
                print(f"\n[{time.time()-t_start:.1f}s] VIDEO FAILED!")
                break
            
            time.sleep(5)
        except Exception as e:
            print(f"  [WARN] Poll error: {e}")
            time.sleep(5)
    
    # Step 3: Download if completed
    if status.get("status", "").lower() in ["completed", "done"]:
        video_urls = status.get("video_urls", [])
        if video_urls:
            download_dir = r"C:\Users\thanh\AIVideo\downloads"
            os.makedirs(download_dir, exist_ok=True)
            
            for idx, url in enumerate(video_urls):
                dest = os.path.join(download_dir, f"test_sora_{int(time.time())}_{idx}.mp4")
                print(f"\n[{time.time()-t_start:.1f}s] Downloading video #{idx+1} to {dest}...")
                try:
                    client.download_video(url, dest, account_id=cookie_path)
                    print(f"[{time.time()-t_start:.1f}s] Downloaded! Size: {os.path.getsize(dest)} bytes")
                except Exception as e:
                    print(f"[ERROR] Download failed: {e}")
        else:
            print("No video URLs found in status response")
    
    t_end = time.time()
    print(f"\n{'='*60}")
    print(f"TOTAL TIME: {t_end - t_start:.1f}s ({(t_end-t_start)/60:.1f} minutes)")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()

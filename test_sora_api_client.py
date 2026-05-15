"""
E2E Test: Sora Pure API Client
Tests the full flow: auth -> create video -> poll -> download
No browser needed!

Usage:
  python test_sora_api_client.py
"""
import os
import sys
import io

# Fix Windows encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sora_tool.core.sora_api_adapter import SoraApiAdapter

COOKIE_FILE = os.path.join(os.path.dirname(__file__), "auth", "sora_1_cookies.json")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "test_api_output")


def main():
    client = SoraApiAdapter()
    
    try:
        print("=" * 60)
        print("SORA API CLIENT - E2E TEST (No Browser!)")
        print("=" * 60)
        print(f"Cookie file: {COOKIE_FILE}")
        print(f"Output dir: {OUTPUT_DIR}")
        print()
        
        # Step 1: Authenticate
        print("[STEP 1] Authenticating...")
        token = client.authenticate(COOKIE_FILE)
        print(f"[STEP 1] OK!")
        print()
        
        # Step 2: Check quota
        print("[STEP 2] Checking quota...")
        quota = client.check_quota()
        remaining = quota.get("rate_limit_and_credit_balance", {}).get("estimated_num_videos_remaining", 0)
        print(f"[STEP 2] OK! Videos remaining: {remaining}")
        print()
        
        if remaining <= 0:
            print("[WARN] No videos remaining! Skipping generation.")
            return
        
        # Step 3: Check prompt safety
        prompt = "A beautiful cinematic shot of ocean waves crashing on a rocky shore at sunset"
        print(f"[STEP 3] Checking prompt moderation...")
        is_safe = client.moderate_prompt(prompt)
        print(f"[STEP 3] Prompt safe: {is_safe}")
        print()
        
        if not is_safe:
            print("[ERROR] Prompt was rejected!")
            return
        
        # Step 4: Create video (2 samples, landscape, 10s)
        print(f"[STEP 4] Creating video...")
        print(f"  Prompt: {prompt}")
        print(f"  Settings: landscape, 10s, 2 videos")
        
        task_ids = client.create_video_api(
            prompt=prompt,
            orientation="landscape",
            duration="10s",
            nsamples=2,
        )
        print(f"[STEP 4] OK! Task IDs: {task_ids}")
        print()
        
        # Step 5: Poll until done
        print("[STEP 5] Waiting for video generation...")
        videos = client.wait_for_videos(task_ids, timeout=300)
        print(f"[STEP 5] Got {len(videos)} video(s)")
        print()
        
        # Step 6: Download
        if videos:
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            for i, video in enumerate(videos):
                url = video.get("downloadable_url") or video.get("url")
                download_urls = video.get("download_urls", {})
                if not url and download_urls:
                    url = download_urls.get("watermark") or download_urls.get("no_watermark")
                
                if url:
                    save_path = os.path.join(OUTPUT_DIR, f"video_{i+1}.mp4")
                    print(f"[STEP 6] Downloading video {i+1}...")
                    client.download_video_file(url, save_path)
                    file_size = os.path.getsize(save_path)
                    print(f"[STEP 6] Saved: {save_path} ({file_size/1024/1024:.1f} MB)")
                else:
                    print(f"[STEP 6] No download URL for video {i+1}")
                    print(f"  Video keys: {list(video.keys())}")
        else:
            print("[STEP 6] No videos returned from polling.")
            print("  Generation may still be in progress on Sora's side.")
        
        print()
        print("=" * 60)
        print("TEST COMPLETE!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n[ERROR] {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()


if __name__ == "__main__":
    main()

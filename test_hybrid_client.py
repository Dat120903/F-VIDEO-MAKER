"""
Test script E2E cho SoraHybridClient - Tạo video bằng kỹ thuật JS fetch injection
"""
import time
import logging

from sora_tool.core.sora_hybrid_client import SoraHybridClient

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')

COOKIE_FILE = r'C:\Users\thanh\AIVideo\auth\sora_1_cookies.json'

def main():
    print("=" * 60)
    print("SORA HYBRID CLIENT - TEST E2E (SYNC)")
    print("=" * 60)

    client = SoraHybridClient(headless=True)  # Chạy nền, không hiện trình duyệt
    
    print("\n[STEP 1] Authenticate (lazy, sẽ khởi động trình duyệt khi cần)...")
    client.authenticate(COOKIE_FILE)
    print("[STEP 1] OK!")

    print("\n[STEP 2] Tạo video qua JS fetch injection...")
    print("  Prompt: A beautiful cinematic shot of ocean waves")

    try:
        job_ids = client._create_video_internal(
            prompt="A beautiful cinematic shot of ocean waves crashing on a rocky shore at sunset",
            duration=5,
            aspect_ratio="16:9",
            nsamples=1
        )
        print(f"[STEP 2] OK! Job IDs: {job_ids}")
    except Exception as e:
        print(f"[ERROR] {e}")
        client.close()
        return

    if not job_ids:
        print("[ERROR] Không nhận được Job ID nào!")
        client.close()
        return

    print(f"\n[STEP 3] Poll trạng thái video... (Job ID: {job_ids[0]})")
    for attempt in range(60):  # Đợi tối đa 5 phút
        time.sleep(5)
        try:
            status, msg, url, prog = client._get_task_status_internal(job_ids[0])
            print(f"  [{attempt + 1}] Status={status} ({prog}%) | {msg}")
            if status == "COMPLETED":
                print(f"\n✅ VIDEO THÀNH CÔNG! URL: {url}")
                break
            elif status == "FAILED":
                print(f"\n❌ Thất bại: {msg}")
                break
        except Exception as e:
            print(f"  Poll lỗi: {e}")
    
    client.close()

if __name__ == "__main__":
    main()

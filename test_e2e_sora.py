import asyncio
import os
import sys
import time

# Add root folder to sys_path to allow absolute imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sora_tool.core.sora_playwright_client import SoraPlaywrightClient

async def run_e2e_test():
    print("================== SORA END-TO-END TEST ==================")
    print("[1] Khởi tạo Client...")
    # Tắt headless để quan sát tận mắt
    client = SoraPlaywrightClient(headless=False)
    
    try:
        # Bước 1: Login và Navigate
        print("\n[2] Mở trình duyệt và login...")
        await client._launch_browser(cookie_path="sora_tool/auth/sora_test_account_cookies.json")
        
        # Bước 2: Send Prompt
        prompt = f"a cute cat drinking coffee at {time.strftime('%H:%M:%S')}"
        print(f"\n[3] Gửi Prompt: '{prompt}'")
        job_id = await client._create_video_async(prompt=prompt, aspect_ratio="16:9", duration="5s")
        print(f" -> Job ID tạo thành công: {job_id}")
        
        # Bước 3: Polling vòng lặp liên tục chờ 100%
        print("\n[4] Bắt đầu Polling vòng lặp bắt Video...")
        video_urls_found = []
        for i in range(60): # 60 * 10 = 600s = 10 phút
            status_data = await client._poll_status_async(job_id, target_count=1)
            status = status_data.get("status")
            progress = status_data.get("progress", 0)
            
            print(f"[{i:02d}] Polling Status: {status} | Progress: {progress}% | Data: {status_data}")
            
            if status == "completed" or progress == 100:
                video_urls_found = status_data.get("video_urls", [])
                print(f" -> XONG! Tìm thấy Video URLs: {video_urls_found}")
                break
            elif status == "failed":
                print(f" -> LỖI TẠO VIDEO! Reason: {status_data.get('error')}")
                break
                
            await asyncio.sleep(10)
            
        if not video_urls_found:
            print("\n[FAIL] Không thể bắt được link Video sau 10 phút!")
            return
            
        # Bước 4: Chuyển sang tải bằng JS Fetch Blob
        print("\n[5] Tiến hành Download 100% trực tiếp bằng Client...")
        output_file = os.path.abspath(f"sora_tool/output/e2e_test_{job_id}.mp4")
        
        download_success = await client._download_video_async(video_urls_found, output_file)
        
        if download_success:
            print(f"\n[SUCCESS] 🎉🎉🎉 ĐÃ TẢI THÀNH CÔNG MP4!!!")
            print(f"File lưu tại: {output_file}")
            
            # Kích hoạt Play file mp4 (Chỉ Windows)
            if os.path.exists(output_file):
                os.startfile(output_file)
        else:
             print("\n[FAIL] Khúc Download bị thất bại! Trả về False/Empty List.")
             
    except Exception as e:
        print(f"\n[CRASH] Script dừng đột ngột do lỗi: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n[6] Đóng trình duyệt...")
        await client.close_async()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(run_e2e_test())

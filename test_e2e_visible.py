"""
Test End-to-End: Chạy Sora Camoufox Visible Mode
Mở trình duyệt hiện lên để User xem trực tiếp.
"""
import sys
import os

# === MONKEY PATCH platformdirs TRƯỚC KHI import camoufox ===
import platformdirs
_original_user_cache_dir = platformdirs.user_cache_dir
def custom_user_cache_dir(appname=None, *args, **kwargs):
    if appname == "camoufox":
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "sora_tool", ".camoufox_cache")
    return _original_user_cache_dir(appname, *args, **kwargs)
platformdirs.user_cache_dir = custom_user_cache_dir

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import asyncio
from sora_tool.core.sora_playwright_client import SoraPlaywrightClient

def main():
    # Cấu hình
    cookie_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "auth", "sora_1_cookies.json")
    image_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_real.jpg")  
    prompt = "giới thiệu quyển sách"
    
    print("=" * 60)
    print("🦊 TEST E2E VISIBLE - Camoufox Firefox")
    print(f"   Cookie : {cookie_path}")
    print(f"   Image  : {image_path}")
    print(f"   Prompt : {prompt}")
    print("=" * 60)
    
    # Khởi tạo client với headless=False (HIỆN BROWSER)
    client = SoraPlaywrightClient(headless=False, slow_mo=100)
    
    try:
        result = client.create_video(
            account_cookie=cookie_path,
            prompt=prompt,
            images=[image_path] if os.path.exists(image_path) else [],
            job_id="test_visible_001"
        )
        print(f"\n✅ KẾT QUẢ: {result}")
    except Exception as e:
        print(f"\n❌ LỖI: {e}")

if __name__ == "__main__":
    main()

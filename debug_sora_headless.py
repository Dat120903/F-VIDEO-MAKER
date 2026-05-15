import asyncio
from sora_tool.core.sora_playwright_client import SoraPlaywrightClient
from pathlib import Path

async def main():
    print("=== TEST SORA HEADLESS: MỞ TRANG ===")
    client = SoraPlaywrightClient(headless=True)
    
    # Path tĩnh tới cookie
    target_cookie = str(Path("sora_tool/auth/cookies_export.json").absolute())
    print(f"Sử dụng cookie: {target_cookie}")
    
    # Bước 1: Khởi động 
    await client._launch_browser(target_cookie)
    
    # Bước 2: Test Gọi Explore/Drafts
    print("Đang gọi _goto_explore()... Cậu chú ý xem có kẹt ở đây không nhé!")
    try:
        # Bọc Timeout 30 giây để biết chắc bị treo
        await asyncio.wait_for(client._goto_explore(), timeout=60)
        print("Truy cập Explore THÀNH CÔNG! Bot không bị kẹt ở bước này!")
    except asyncio.TimeoutError:
        print("\n[BÁO ĐỘNG] LỖI CỰC KỲ NGHIÊM TRỌNG: Lệnh _goto_explore() ĐÃ BỊ TREO CỨNG (> 60 Giây) !!!")
    except Exception as e:
        print(f"\n[LỖI BUG HỆ THỐNG]: {e}")
        
    await client.close_async()

if __name__ == "__main__":
    asyncio.run(main())

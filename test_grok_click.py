import asyncio
from playwright.async_api import async_playwright

async def run_grok_test():
    print(">>> Bắt đầu giả lập tương tác trang /saved")
    
    async with async_playwright() as p:
        # Chạy Chromium với context giữ nguyên cookie ở thư mục tạm
        context = await p.chromium.launch_persistent_context(
            user_data_dir="temp_grok_profile",
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        page = context.pages[0] if context.pages else await context.new_page()
        
        url = "https://grok.com/imagine/saved"
        print(f"Mở trang: {url}")
        print("VUI LÒNG ĐĂNG NHẬP / VƯỢT CLOUDFLARE BẰNG TAY TỪNG BƯỚC...")
        await page.goto(url)
        
        print("Bot Đang Chờ Cậu thao tác Đăng Nhập / Vượt CF...")
        
        while True:
            await asyncio.sleep(5)
            try:
                # 3. Dò tìm nút Tỷ Lệ (16:9/9:16)
                ratio_btns = page.locator('button:has-text("16:9"), button:has-text("9:16"), div:has-text("16:9"), span:has-text("16:9")')
                count = await ratio_btns.count()
                if count > 0:
                    for i in range(count):
                        el = ratio_btns.nth(i)
                        visible = await el.is_visible()
                        if visible:
                            with open("grok_elements.txt", "a", encoding="utf-8") as f:
                                f.write(f"\n--- Đã tìm thấy {count} Selector Tỷ lệ khung hình ---\n")
                                html = await el.evaluate("el => el.outerHTML")
                                f.write(f"[{i}] Ratio Element: {html}\n")
                                
                                # Nếu có nút tỷ lệ, dò luôn Input và nút Kẹp File
                                inputs = page.locator('div.ProseMirror, textarea, input[type="text"]').last
                                in_html = await inputs.evaluate("el => el.outerHTML")
                                f.write(f"-> Input Prompt: {in_html}\n")
                                
                                file_btns = page.locator('button[aria-label*="Attach"], button svg, input[type="file"]')
                                for fi in range(await file_btns.count()):
                                    v = await file_btns.nth(fi).is_visible()
                                    if v:
                                        btn_html = await file_btns.nth(fi).evaluate("el => el.outerHTML")
                                        f.write(f"-> Attach Btn [{fi}]: {btn_html}\n")
                            print(">>> DUYỆT XONG TOẠ ĐỘ! ĐÃ LƯU VÀO FILE grok_elements.txt <<<")
                else:
                    print("Đang chờ Cậu Đăng Nhập xong để thấy các nút 16:9...")
            except Exception as e:
                print(f"Vẫn đang chờ... {str(e)[:50]}")


if __name__ == "__main__":
    asyncio.run(run_grok_test())

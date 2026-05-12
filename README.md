# 🎬 F-Video-Maker (AI Video Automation)

Phần mềm Desktop tự động hóa việc tạo, theo dõi và tải video từ các nền tảng AI Video phổ biến bao gồm: **Sora (OpenAI)**, **Veo3 (Google)**, và **Grok Aurora (xAI)**.

Phần mềm sử dụng công nghệ Browser Automation (Playwright + Camoufox) để bypass chống bot, tự động nhập prompt và download video.

## 1. Cấu Trúc Dự Án
- `sora_tool/` - Core module (Python). Chứa toàn bộ logic xử lý Playwright, quản lý hàng đợi, và tích hợp AI.
- `F-Video-Maker.spec` - Cấu hình build cho PyInstaller.
- `chrome_data/` và `auth/` - Chứa dữ liệu phiên đăng nhập trình duyệt.

## 2. Những Gì Bạn Cần Tải & Cài Đặt (Từ Source)
Yêu cầu: **Python 3.12**

1. Cài đặt các thư viện cần thiết:
```bash
pip install -r sora_tool/requirements.txt
```
2. **QUAN TRỌNG:** Tải module trình duyệt của Playwright:
```bash
playwright install chromium
```

## 3. Hướng Dẫn Vận Hành
**Chạy giao diện phần mềm:**
```bash
python sora_tool/run_gui.py
```

**Build thành file EXE cho người dùng cuối:**
```bash
python build_exe.py
# (Hoặc chạy: pyinstaller F-Video-Maker.spec --noconfirm)
```

## 4. Lưu Ý Dành Cho Dev
- **Cookie Session:** Ứng dụng hoạt động dựa trên việc bạn phải đăng nhập sẵn (hoặc import cookie) vào các nền tảng AI qua trình duyệt ẩn.
- Nếu gặp lỗi "Connection reset" hoặc bị nền tảng chặn, hãy thử đổi profile hoặc xóa thư mục `chrome_data` để tạo phiên mới bằng Camoufox.

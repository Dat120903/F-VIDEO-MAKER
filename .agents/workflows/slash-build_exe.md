---
description: đóng gói ứng dụng sora/veo3 thành file exe bằng pyinstaller
---
# Hướng dẫn đóng gói ứng dụng AI Video Generator (Sora/Veo3)
Khi cần tạo bản phân phối (file .exe) cho phần mềm này để chạy trên các máy tính Windows khác mà không cần cài đặt Python.

## Bước 1: Chạy file build_exe.py
Hệ thống đã được trang bị sẵn một file kịch bản tự động đóng gói tên là `build_exe.py` nằm ở thư mục gốc của dự án (`C:\Users\thanh\AIVideo\build_exe.py`).

Mở Terminal tại thư mục `AIVideo` và chạy lệnh sau:
```bash
python build_exe.py
```

## Bước 2: Quá trình đóng gói (Tự động)
Kịch bản này sẽ tự động thực hiện các bước sau:
1. Cài đặt `pyinstaller` và các thư viện cần thiết nếu chưa có.
2. Tự động tìm đường dẫn của trình duyệt ảo (Playwright driver) và cuộn nó vào bên trong cấu hình của PyInstaller (sử dụng cờ `--add-data`). Điều này **BẮT BUỘC KHÔNG THỂ THIẾU** để con bot có thể mở được màn hình Chrome/Edge ảo.
3. Đóng gói toàn bộ mã nguồn python thành 1 thư mục duy nhất (chế độ `--onedir`). 
4. Chế độ `--windowed` được sử dụng để khi người dùng cuối mở app, họ sẽ không bị hiện cái bảng đen Terminal ức chế lên màn hình.
5. Tên mặc định của ứng dụng khi xuất ra sẽ là `AI_Video_Generator.exe`.

## Bước 3: Lấy kết quả đem đi phân phối
1. Đợi lệnh chạy xong (khoảng 1-3 phút). 
2. Mở thư mục `dist/AI_Video_Generator`.
3. **CẢNH BÁO QUAN TRỌNG:** Khi mang phần mềm sang máy khác, không được copy mỗi cái file `.exe`. Bạn **PHẢI** nén (zip/rar) và copy *toàn bộ* cái thư mục `AI_Video_Generator` đó đi, vì nó chứa các thư viện đi kèm bên trong.
4. Tại máy người nhận, ở lần mở phần mềm đầu tiên, yêu cầu máy họ phải có kết nối mạng internet để lõi Chromium của Playwright tự động tải ngầm về setup. Kể từ lần thứ 2 trở đi sẽ tải siêu tốc.

import os
import subprocess
import sys
from pathlib import Path

def setup_and_build():
    print("="*60)
    print("BẮT ĐẦU ĐÓNG GÓI SORA TOOL THÀNH FILE .EXE")
    print("="*60)
    
    # 1. Install PyInstaller
    print("[1/3] Cài đặt PyInstaller...")
    subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller", "Pillow"], check=True)
    
    # 2. Get Playwright path to bundle its drivers
    print("[2/3] Tìm đường dẫn Playwright driver và các thư viện dữ liệu...")
    try:
        import playwright
    except ImportError:
        print("Không tìm thấy playwright. Đang cài đặt...")
        subprocess.run([sys.executable, "-m", "pip", "install", "playwright"], check=True)
        import playwright
        
    playwright_path = Path(playwright.__file__).parent
    
    # Format for Pyinstaller --add-data: "source;destination" on Windows
    add_data_playwright = f"{playwright_path};playwright"

    # Get apify_fingerprint_datapoints data path
    try:
        import apify_fingerprint_datapoints
    except ImportError:
        print("Không tìm thấy apify_fingerprint_datapoints. Đang cài đặt...")
        subprocess.run([sys.executable, "-m", "pip", "install", "apify-fingerprint-datapoints"], check=True)
        import apify_fingerprint_datapoints
        
    apify_data_path = Path(apify_fingerprint_datapoints.__file__).parent / "data"
    add_data_apify = f"{apify_data_path};apify_fingerprint_datapoints/data"
    
    # 3. Build with PyInstaller
    print("[3/3] Đang tiến hành đóng gói (Sẽ mất khoảng 1-3 phút)...")
    
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", "F-Video-Maker",
        "--noconfirm",         # Overwrite output directory without asking
        "--onedir",            # Create a one-folder bundle containing the executable (Better for big packages)
        "--windowed",          # Don't show the command prompt when running (GUI only)
        "--add-data", add_data_playwright,
        "--add-data", add_data_apify,
        "--collect-all", "camoufox",
        "--collect-all", "browserforge",
        "--collect-all", "apify_fingerprint_datapoints",
        "--collect-all", "language_tags",
        "--icon", "NONE",      # You can change to a .ico file if you have one
        os.path.join("sora_tool", "run_gui.py")
    ]
    
    print(f"Lệnh build: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)
    
    print("="*60)
    print("ĐÓNG GÓI THÀNH CÔNG!")
    print("File chạy của bạn nằm trong thư mục: dist/F-Video-Maker/F-Video-Maker.exe")
    print("="*60)
    print("LƯU Ý KHI MANG ĐI MÁY KHÁC:")
    print("1. Hãy copy nguyên CẢ THƯ MỤC 'dist/F-Video-Maker' mang đi, đừng chỉ copy mỗi file .exe")
    print("2. Máy người nhận ở lần chạy ĐẦU TIÊN phải có mạng để tool tự động tải lõi Chromium ngầm nếu thiếu.")

if __name__ == "__main__":
    setup_and_build()

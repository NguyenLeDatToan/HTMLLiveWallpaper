import os
import sys
import signal
import json

# Thêm thư mục gốc vào PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from PyQt5.QtWidgets import QApplication
from src.core.wallpaper import TransparentWindow

# Tạo một biến toàn cục để lưu trữ ứng dụng
app = None

def signal_handler(sig, frame):
    """Xử lý tín hiệu Ctrl+C để đóng ứng dụng"""
    if app is not None:
        app.quit()
    sys.exit(0)

# Đăng ký xử lý tín hiệu
signal.signal(signal.SIGINT, signal_handler)

def create_window_for_screen(screen, html_path):
    """Tạo một cửa sổ cho màn hình cụ thể"""
    window = TransparentWindow(html_path)
    window.setGeometry(screen.geometry())
    window.show()
    return window

def load_wallpaper_config():
    """Tải cấu hình hình nền từ file JSON"""
    config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'temp', 'wallpaper_config.json')
    default_html = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'templates', 'index.html')
    
    try:
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                if os.path.exists(config.get('html_path', '')):
                    return config['html_path']
    except Exception as e:
        print(f"Lỗi khi đọc cấu hình: {e}")
    
    return default_html

def main():
    global app
    app = QApplication(sys.argv)
    
    # Thiết lập bộ lọc sự kiện để bắt phím tắt
    def event_filter(obj, event):
        if event.type() == event.KeyPress:
            if event.key() == Qt.Key_C and (event.modifiers() & Qt.ControlModifier):
                app.quit()
                return True
        return False
        
    app.installEventFilter(app)
    app.eventFilter = event_filter
    
    # Tải đường dẫn file HTML từ cấu hình
    html_path = load_wallpaper_config()
    
    # Tạo cửa sổ cho mỗi màn hình
    screens = app.screens()
    windows = []
    
    for screen in screens:
        window = create_window_for_screen(screen, html_path)
        windows.append(window)
    
    # Thêm xử lý khi thay đổi cấu hình màn hình
    def screen_added(screen):
        window = create_window_for_screen(screen, html_path)
        windows.append(window)
    
    def screen_removed(screen):
        for window in windows[:]:
            if window.screen() == screen:
                window.close()
                windows.remove(window)
    
    app.screenAdded.connect(screen_added)
    app.screenRemoved.connect(screen_removed)
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    # Ẩn console trên Windows
    if sys.platform == 'win32':
        import ctypes
        # Ẩn cửa sổ console
        ctypes.windll.user32.ShowWindow(ctypes.windll.kernel32.GetConsoleWindow(), 0)
    
    main()

import sys
import os
from PyQt5.QtCore import QUrl, Qt, QTimer, QPoint
from PyQt5.QtWidgets import QApplication, QWidget
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtGui import QPainter, QColor, QPen, QScreen

try:
    import win32gui
    import win32con
    import win32api
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False
    print("Chú ý: win32gui không khả dụng, ứng dụng có thể không hoạt động đúng cách")
    print("Cài đặt: pip install pywin32")

class TransparentWindow(QWidget):
    def __init__(self, html_file):
        super().__init__()
        self.html_file = html_file
        self.init_ui()
        
    def init_ui(self):
        # Thiết lập cửa sổ trong suốt
        self.setWindowFlags(
            Qt.FramelessWindowHint | 
            Qt.WindowStaysOnBottomHint | 
            Qt.Tool |
            Qt.WindowTransparentForInput  # Cho phép sự kiện chuột đi qua cửa sổ
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_NoSystemBackground, True)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)  # Thêm thuộc tính này
        
        # Lấy kích thước màn hình và vùng làm việc (không bao gồm taskbar)
        screen = QApplication.primaryScreen()
        screen_geometry = screen.availableGeometry()  # Sử dụng availableGeometry() thay vì geometry()
        self.setGeometry(screen_geometry)
        
        # Lưu lại kích thước màn hình để sử dụng sau này
        self.screen_geometry = screen_geometry
        
        # Tạo WebEngineView để hiển thị nội dung HTML
        self.web_view = QWebEngineView(self)
        self.web_view.setGeometry(screen_geometry)
        self.web_view.setAttribute(Qt.WA_TranslucentBackground, True)
        self.web_view.page().setBackgroundColor(Qt.transparent)
        
        # Đảm bảo cửa sổ không nhận sự kiện chuột
        self.setWindowFlags(self.windowFlags() | 
                          Qt.WindowTransparentForInput | 
                          Qt.WindowDoesNotAcceptFocus)
        
        # Tải file HTML với xử lý lỗi
        self.load_html_file()
        
        # Ẩn thanh tiêu đề và nút đóng
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint)
        
        # Đặt cửa sổ luôn ở dưới cùng
        if WIN32_AVAILABLE:
            hwnd = self.winId().__int__()
            win32gui.SetWindowPos(hwnd, win32con.HWND_BOTTOM, 0, 0, 0, 0, 
                                win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | 
                                win32con.SWP_NOACTIVATE)
                                
    def load_html_file(self):
        """Tải file HTML với xử lý lỗi"""
        try:
            if not os.path.exists(self.html_file):
                print(f"Cảnh báo: Không tìm thấy file {self.html_file}")
                self.load_default_html()
                return
                
            # Chuyển đổi đường dẫn file sang URL
            file_url = QUrl.fromLocalFile(os.path.abspath(self.html_file)).toString()
            
            # Bật các tính năng cần thiết cho WebEngine
            settings = self.web_view.settings()
            settings.setAttribute(settings.JavascriptEnabled, True)
            settings.setAttribute(settings.LocalStorageEnabled, True)
            settings.setAttribute(settings.LocalContentCanAccessFileUrls, True)
            settings.setAttribute(settings.AllowRunningInsecureContent, True)
            
            # Kết nối sự kiện tải trang
            self.web_view.loadFinished.connect(self.on_load_finished)
            
            # Tải trang
            self.web_view.setUrl(QUrl(file_url))
            
        except Exception as e:
            print(f"Lỗi khi tải file HTML: {e}")
            self.load_default_html()
    
    def load_default_html(self):
        """Tải file HTML mặc định nếu có lỗi"""
        try:
            default_html = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                'templates',
                'index.html'
            )
            if os.path.exists(default_html):
                self.html_file = default_html
                self.web_view.setUrl(QUrl.fromLocalFile(os.path.abspath(default_html)))
                print(f"Đã tải file mặc định: {default_html}")
            else:
                print("Không tìm thấy file HTML mặc định")
        except Exception as e:
            print(f"Lỗi khi tải file HTML mặc định: {e}")
    
    def on_load_finished(self, success):
        """Xử lý khi tải trang hoàn tất"""
        if not success:
            print(f"Không thể tải trang: {self.html_file}")
            self.load_default_html()
    
    def paintEvent(self, event):
        # Vẽ nền trong suốt
        painter = QPainter(self)
        painter.setCompositionMode(QPainter.CompositionMode_Clear)
        painter.fillRect(self.rect(), Qt.transparent)
        
    def closeEvent(self, event):
        # Xử lý khi đóng ứng dụng
        self.web_view.deleteLater()
        event.accept()
        
    def eventFilter(self, obj, event):
        # Cho phép sự kiện chuột phải đi qua cửa sổ
        if event.type() == event.MouseButtonPress and event.button() == Qt.RightButton:
            return False  # Cho phép sự kiện đi qua
        return super().eventFilter(obj, event)
        
    def mousePressEvent(self, event):
        # Cho phép sự kiện chuột phải đi qua
        if event.button() == Qt.RightButton:
            event.ignore()
            return
            
        super().mousePressEvent(event)
        
    def mouseReleaseEvent(self, event):
        # Cho phép sự kiện chuột phải đi qua
        if event.button() == Qt.RightButton:
            event.ignore()
            return
            
        super().mouseReleaseEvent(event)

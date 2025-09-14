import sys
import os
import json
import subprocess
import psutil
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QListWidget, QPushButton, 
                             QFileDialog, QMessageBox, QStyle, QListWidgetItem,
                             QSlider, QComboBox, QFrame, QStackedWidget)
from PyQt5.QtCore import Qt, QSettings, QSize, QStandardPaths, QTimer, QUrl
from PyQt5.QtGui import QIcon, QFont, QColor, QPixmap, QDesktopServices
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineSettings

# Import settings dialog
from settings_dialog import SettingsDialog

class WallpaperManager(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Quản lý hình nền HTML")
        self.setMinimumSize(900, 700)
        
        # Cấu hình
        self.settings = QSettings("HTMLLiveWallpaper", "WallpaperManager")
        self.current_wallpaper = None
        
        # Đường dẫn lưu cấu hình
        self.config_dir = os.path.join(
            QStandardPaths.writableLocation(QStandardPaths.AppDataLocation),
            "HTMLLiveWallpaper"
        )
        os.makedirs(self.config_dir, exist_ok=True)
        self.config_path = os.path.join(self.config_dir, "wallpaper_config.json")
        
        # Giao diện
        self.setup_ui()
        
        # Tải danh sách hình nền đã lưu
        self.load_wallpapers()
    
    def setup_ui(self):
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        self.setup_sidebar(main_layout)
        
        # Main content area
        self.setup_main_content(main_layout)
    
    def setup_sidebar(self, main_layout):
        # Sidebar widget
        sidebar = QWidget()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("""
            QWidget {
                background-color: #2c3e50;
                color: white;
                font-size: 14px;
            }
            QPushButton {
                background-color: #34495e;
                border: none;
                color: white;
                padding: 10px;
                text-align: left;
                border-radius: 4px;
                margin: 5px 10px;
            }
            QPushButton:hover {
                background-color: #3d566e;
            }
            QPushButton#add_wallpaper_btn {
                background-color: #27ae60;
                font-weight: bold;
            }
            QPushButton#add_wallpaper_btn:hover {
                background-color: #2ecc71;
            }
        """)
        
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 20, 0, 20)
        sidebar_layout.setSpacing(10)
        
        # App title
        title = QLabel("Wallpaper Manager")
        title.setStyleSheet("font-size: 18px; font-weight: bold; padding: 0 20px;")
        title.setFixedHeight(40)
        sidebar_layout.addWidget(title)
        
        # Add wallpaper button
        add_btn = QPushButton("Thêm hình nền mới")
        add_btn.setObjectName("add_wallpaper_btn")
        add_btn.setIcon(self.style().standardIcon(getattr(self.style(), 'SP_FileIcon')))
        add_btn.clicked.connect(self.add_wallpaper)
        sidebar_layout.addWidget(add_btn)
        
        # Wallpaper list
        self.wallpaper_list = QListWidget()
        self.wallpaper_list.setIconSize(QSize(40, 30))
        self.wallpaper_list.itemClicked.connect(self.on_wallpaper_selected)
        self.wallpaper_list.setStyleSheet("""
            QListWidget {
                background-color: #34495e;
                border: none;
                color: white;
                padding: 5px;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #2c3e50;
            }
            QListWidget::item:selected {
                background-color: #3498db;
            }
        """)
        sidebar_layout.addWidget(self.wallpaper_list)
        
        # Add to main layout
        main_layout.addWidget(sidebar)
    
    def setup_main_content(self, main_layout):
        # Main content area
        content = QWidget()
        content.setStyleSheet("background-color: #ecf0f1;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(20, 20, 20, 20)
        
        # Status area
        self.status_container = QWidget()
        status_layout = QHBoxLayout(self.status_container)
        status_layout.setContentsMargins(0, 0, 0, 10)
        
        status_icon = QLabel("🔄")
        status_icon.setStyleSheet("font-size: 16px; margin-right: 5px;")
        
        self.status_label = QLabel("Chưa có hình nền nào được chọn")
        self.status_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #7f8c8d;
                padding: 5px 10px;
                background-color: #f8f9fa;
                border-radius: 4px;
                border: 1px solid #e0e0e0;
            }
        """)
        
        status_layout.addWidget(status_icon)
        status_layout.addWidget(self.status_label, 1)
        content_layout.addWidget(self.status_container)
        
        # Preview area
        preview_label = QLabel("Xem trước")
        preview_label.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 10px;")
        content_layout.addWidget(preview_label)
        
        self.preview = QLabel()
        self.preview.setMinimumHeight(300)
        self.preview.setStyleSheet("""
            QLabel {
                background-color: white;
                border: 2px dashed #bdc3c7;
                border-radius: 4px;
            }
        """)
        self.preview.setAlignment(Qt.AlignCenter)
        content_layout.addWidget(self.preview)
        
        # Controls
        controls = QHBoxLayout()
        
        # Apply button
        self.apply_btn = QPushButton("Áp dụng hình nền")
        self.apply_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 10px 20px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.apply_btn.clicked.connect(self.apply_wallpaper)
        self.apply_btn.setEnabled(False)
        controls.addWidget(self.apply_btn)
        
        # Stop button
        self.stop_btn = QPushButton("Tắt hình nền")
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                padding: 10px 20px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        self.stop_btn.clicked.connect(self.stop_wallpaper)
        controls.addWidget(self.stop_btn)
        
        # Settings
        settings_btn = QPushButton("Cài đặt")
        settings_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                padding: 10px 20px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        settings_btn.clicked.connect(self.show_settings)
        controls.addWidget(settings_btn)
        
        content_layout.addLayout(controls)
        
        # Add to main layout
        main_layout.addWidget(content, 1)
    
    def load_wallpapers(self):
        # Load wallpapers from settings
        wallpapers = self.settings.value("wallpapers", [])
        self.wallpaper_list.clear()
        
        # Thêm mặc định các file HTML trong thư mục templates
        templates_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'templates')
        
        # Thêm các file HTML từ thư mục templates
        for file in os.listdir(templates_dir):
            if file.endswith('.html'):
                path = os.path.join(templates_dir, file)
                if path not in wallpapers:
                    wallpapers.append(path)
        
        # Thêm các file đã lưu
        for path in wallpapers:
            if os.path.exists(path) and path.endswith('.html'):
                item = QListWidgetItem(os.path.basename(path))
                item.setData(Qt.UserRole, path)
                self.wallpaper_list.addItem(item)
    
    def add_wallpaper(self):
        # Mở hộp thoại chọn file HTML
        file_dialog = QFileDialog()
        file_dialog.setFileMode(QFileDialog.ExistingFiles)
        file_dialog.setNameFilter("HTML Files (*.html)")
        
        # Đặt thư mục mặc định là thư mục templates
        templates_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'templates')
        file_dialog.setDirectory(templates_dir)
        
        if file_dialog.exec_():
            selected_files = file_dialog.selectedFiles()
            wallpapers = self.settings.value("wallpapers", [])
            
            for file in selected_files:
                if file.endswith('.html') and file not in wallpapers:
                    wallpapers.append(file)
                    
                    # Thêm vào danh sách
                    item = QListWidgetItem(os.path.basename(file))
                    item.setData(Qt.UserRole, file)
                    self.wallpaper_list.addItem(item)
            
            # Lưu cài đặt
            self.settings.setValue("wallpapers", wallpapers)
    
    def update_status(self, message, is_error=False):
        """Cập nhật trạng thái hiển thị"""
        if hasattr(self, 'status_label'):
            # Cập nhật màu sắc dựa trên trạng thái
            style = """
                QLabel {
                    font-size: 14px;
                    padding: 5px 10px;
                    border-radius: 4px;
                    border: 1px solid #e0e0e0;
                    %s
                }
            """
            
            if is_error:
                style = style % """
                    color: #e74c3c;
                    background-color: #fde8e8;
                    border-color: #f5c6cb;
                """
            else:
                style = style % """
                    color: #2980b9;
                    background-color: #e3f2fd;
                    border-color: #b3e0ff;
                """
            
            self.status_label.setStyleSheet(style)
            self.status_label.setText(message)
            
            # Cập nhật icon
            icon = self.status_container.findChild(QLabel)
            if icon:
                icon.setText("❌" if is_error else "ℹ️")
    
    def on_wallpaper_selected(self, item):
        # Hiển thị thông tin file HTML được chọn
        path = item.data(Qt.UserRole)
        file_name = os.path.basename(path)
        
        # Cập nhật trạng thái
        self.update_status(f"Đã chọn: {file_name}")
        
        # Lưu đường dẫn hình nền hiện tại
        self.current_wallpaper = path
        self.apply_btn.setEnabled(True)
        
        # Tạo web view để xem trước
        if not hasattr(self, 'preview_webview'):
            self.preview_webview = QWebEngineView()
            self.preview_webview.setContextMenuPolicy(Qt.NoContextMenu)
            self.preview_webview.settings().setAttribute(QWebEngineSettings.JavascriptEnabled, True)
            self.preview_webview.settings().setAttribute(QWebEngineSettings.LocalStorageEnabled, True)
            self.preview_webview.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessFileUrls, True)
            
            # Thêm web view vào layout
            layout = self.preview.parent().layout()
            if layout is None:
                layout = QVBoxLayout()
                self.preview.parent().setLayout(layout)
            
            # Xóa widget cũ nếu có
            for i in reversed(range(layout.count())): 
                widget = layout.itemAt(i).widget()
                if widget is not None:
                    widget.setParent(None)
            
            # Thêm preview container
            container = QWidget()
            container.setStyleSheet("""
                QWidget {
                    background-color: white;
                    border: 2px solid #bdc3c7;
                    border-radius: 4px;
                }
            """)
            
            # Thêm thanh tiêu đề
            title_bar = QLabel(f"Xem trước: {file_name}")
            title_bar.setStyleSheet("""
                QLabel {
                    background-color: #3498db;
                    color: white;
                    padding: 5px 10px;
                    font-weight: bold;
                    border-top-left-radius: 2px;
                    border-top-right-radius: 2px;
                }
            """)
            title_bar.setFixedHeight(30)
            
            # Thêm nút thu phóng
            zoom_layout = QHBoxLayout()
            zoom_layout.setContentsMargins(5, 0, 5, 5)
            
            zoom_label = QLabel("Thu phóng:")
            zoom_label.setStyleSheet("font-size: 11px;")
            
            self.zoom_slider = QSlider(Qt.Horizontal)
            self.zoom_slider.setMinimum(25)
            self.zoom_slider.setMaximum(200)
            self.zoom_slider.setValue(100)
            self.zoom_slider.setFixedWidth(150)
            self.zoom_slider.valueChanged.connect(self.update_zoom)
            
            zoom_layout.addWidget(zoom_label)
            zoom_layout.addWidget(self.zoom_slider)
            zoom_layout.addStretch()
            
            # Thêm các thành phần vào container
            container_layout = QVBoxLayout(container)
            container_layout.setContentsMargins(0, 0, 0, 0)
            container_layout.setSpacing(0)
            container_layout.addWidget(title_bar)
            container_layout.addLayout(zoom_layout)
            container_layout.addWidget(self.preview_webview)
            
            # Thêm container vào layout chính
            layout.addWidget(container)
        
        # Tải file HTML để xem trước
        try:
            if os.path.exists(path):
                # Tạo đường dẫn URL đầy đủ
                file_url = QUrl.fromLocalFile(os.path.abspath(path)).toString()
                self.preview_webview.setUrl(QUrl(file_url))
                
                # Cập nhật tiêu đề
                title = self.preview_webview.parent().findChild(QLabel)
                if title:
                    title.setText(f"Xem trước: {file_name}")
            else:
                self.show_error_preview("Không tìm thấy file")
        except Exception as e:
            self.show_error_preview(f"Lỗi tải file: {str(e)}")
    
    def update_zoom(self, value):
        """Cập nhật tỷ lệ thu phóng cho preview"""
        if hasattr(self, 'preview_webview'):
            self.preview_webview.setZoomFactor(value / 100.0)
    
    def show_error_preview(self, message):
        """Hiển thị thông báo lỗi trong khung preview"""
        if hasattr(self, 'preview_webview'):
            self.preview_webview.setHtml(f"""
                <html>
                <body style="
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    height: 100%;
                    margin: 0;
                    font-family: Arial, sans-serif;
                    color: #e74c3c;
                    text-align: center;
                    padding: 20px;
                ">
                    <div>
                        <div style="font-size: 48px; margin-bottom: 10px;">⚠️</div>
                        <div>{message}</div>
                    </div>
                </body>
                </html>
            """)
        
        # Lưu đường dẫn hình nền hiện tại
        self.current_wallpaper = path
        self.apply_btn.setEnabled(True)
    
    def apply_wallpaper(self):
        # Apply the selected wallpaper
        if hasattr(self, 'current_wallpaper'):
            try:
                self.update_status("Đang áp dụng hình nền...")
                # Tạo file tạm để lưu đường dẫn HTML
                import tempfile
                import json
                
                # Tạo thư mục tạm nếu chưa có
                temp_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'temp')
                os.makedirs(temp_dir, exist_ok=True)
                
                # Lưu đường dẫn HTML vào file tạm
                config_path = os.path.join(temp_dir, 'wallpaper_config.json')
                with open(config_path, 'w', encoding='utf-8') as f:
                    json.dump({'html_path': self.current_wallpaper}, f)
                
                # Khởi động lại ứng dụng wallpaper
                self.restart_wallpaper()
                self.update_status(f"Đã áp dụng hình nền: {os.path.basename(self.current_wallpaper)}")
            except Exception as e:
                error_msg = f"Lỗi: {str(e)}"
                self.update_status(error_msg, is_error=True)
                QMessageBox.critical(self, "Lỗi", f"Không thể áp dụng hình nền: {str(e)}")
    
    def restart_wallpaper(self):
        """Khởi động lại ứng dụng hình nền"""
        import subprocess
        import sys
        import os
        
        # Tìm và đóng các instance cũ của wallpaper
        if sys.platform == 'win32':
            current_pid = os.getpid()
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    # Kiểm tra xem có phải là process wallpaper không
                    if ('python' in proc.info['name'].lower() or 
                        'python.exe' in proc.info['name'].lower()) and \
                       len(proc.info['cmdline']) > 1 and \
                       'main.py' in ' '.join(proc.info['cmdline']) and \
                       proc.info['pid'] != current_pid:
                        proc.terminate()
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
        
        # Khởi động lại ứng dụng
        main_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'main.py')
        
        # Tạo startupinfo để ẩn cửa sổ console trên Windows
        startupinfo = None
        if sys.platform == 'win32':
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
        
        # Chạy ứng dụng ẩn
        subprocess.Popen(
            [sys.executable, main_script],
            startupinfo=startupinfo,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
    
    def stop_wallpaper(self):
        """Dừng tất cả các tiến trình hình nền đang chạy"""
        try:
            if sys.platform == 'win32':
                current_pid = os.getpid()
                wallpaper_stopped = False
                
                for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                    try:
                        # Tìm các tiến trình Python đang chạy main.py
                        if ('python' in proc.info['name'].lower() or 
                            'python.exe' in proc.info['name'].lower()) and \
                           len(proc.info['cmdline']) > 1 and \
                           'main.py' in ' '.join(proc.info['cmdline']) and \
                           proc.info['pid'] != current_pid:
                            
                            # Dừng tiến trình
                            proc.terminate()
                            wallpaper_stopped = True
                            
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        continue
                
                pass  # Không hiển thị thông báo
                    
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể tắt hình nền: {str(e)}")
    
    def show_settings(self):
        # Kiểm tra xem đã chọn hình nền chưa
        if not hasattr(self, 'current_wallpaper') or not self.current_wallpaper:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn một hình nền trước khi mở cài đặt")
            return
            
        # Tạo và hiển thị hộp thoại cài đặt
        dialog = SettingsDialog(self.config_path, self)
        dialog.settings_updated.connect(self.on_settings_updated)
        dialog.exec_()
    
    def load_config(self):
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # Ensure required fields exist
                    if 'objects' not in config:
                        config['objects'] = self.get_default_objects()
                    return config
        except Exception as e:
            print(f"Error loading config: {e}")
        
        # Default config
        return {
            'background_color': '#000000',
            'opacity': 100,
            'objects': self.get_default_objects()
        }
        
    def get_default_objects(self):
        """Return default objects configuration"""
        return {
            'clock': {
                'type': 'text',
                'text': '12:00:00',
                'color': '#ffffff',
                'size': 48,
                'x': 50,
                'y': 50,
                'font': 'Arial'
            },
            'date': {
                'type': 'text',
                'text': 'Thứ 2, 01/01/2024',
                'color': '#cccccc',
                'size': 24,
                'x': 50,
                'y': 100,
                'font': 'Arial'
            },
            'weather': {
                'type': 'text',
                'text': 'Hà Nội: 28°C ☀️',
                'color': '#ffffff',
                'size': 32,
                'x': 50,
                'y': 150,
                'font': 'Arial'
            }
        }
    
    def on_settings_updated(self, config):
        """Xử lý khi cài đặt được cập nhật"""
        # Lưu cấu hình
        try:
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            # Nếu hình nền đang chạy, khởi động lại để áp dụng cài đặt mới
            if self.is_wallpaper_running():
                self.restart_wallpaper()
                
            QMessageBox.information(self, "Thành công", "Đã cập nhật cài đặt và áp dụng cho hình nền hiện tại")
            
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể lưu cài đặt: {str(e)}")
    
    def is_wallpaper_running(self):
        """Kiểm tra xem có tiến trình hình nền nào đang chạy không"""
        try:
            current_pid = os.getpid()
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    if ('python' in proc.info['name'].lower() or 
                        'python.exe' in proc.info['name'].lower()) and \
                       len(proc.info['cmdline']) > 1 and \
                       'main.py' in ' '.join(proc.info['cmdline']) and \
                       proc.info['pid'] != current_pid:
                        return True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
        except Exception:
            pass
        return False

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle("Fusion")
    
    # Create and show the main window
    window = WallpaperManager()
    window.show()
    
    sys.exit(app.exec_())

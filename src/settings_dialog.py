from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                           QLineEdit, QPushButton, QColorDialog, QComboBox,
                           QSpinBox, QDoubleSpinBox, QFormLayout, QScrollArea,
                           QWidget, QFileDialog, QMessageBox, QGroupBox,
                           QDialogButtonBox)
from PyQt5.QtCore import Qt, pyqtSignal, pyqtSlot
from PyQt5.QtGui import QColor, QPixmap, QIcon, QPainter, QPen
import json
import os

def get_style(style_name, **kwargs):
    """Helper function to get style strings with optional formatting"""
    styles = {
        'scroll_area': """
            QScrollArea {
                background-color: #f5f7fa;
                border: none;
            }
            QScrollBar:vertical {
                border: none;
                background: #f1f1f1;
                width: 8px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #c1c1c1;
                min-height: 20px;
                border-radius: 4px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """,
        'group_box': """
            QGroupBox {
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                margin-top: 5px;
                padding: 5px 0px 15px 0px;
                background-color: white;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px;
                color: #4a6fa5;
                font-weight: bold;
            }
        """,
        'button_box': """
            QDialogButtonBox {
                background-color: #f5f7fa;
                padding: 15px;
                border-top: 1px solid #e0e0e0;
            }
            QPushButton {
                background-color: #4a6fa5;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                min-width: 80px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #3a5a80;
            }
            QPushButton:pressed {
                background-color: #2c4a6b;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """,
        'input_field': """
            QLineEdit, QComboBox, QSpinBox {
                border: 1px solid #d0d0d0;
                border-radius: 4px;
                padding: 6px 8px;
                min-height: 24px;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
                border: 1px solid #4a6fa5;
            }
        """,
        'section_header': """
            QLabel {
                color: #4a6fa5;
                font-size: 14px;
                font-weight: bold;
                margin: 10px 0 5px 0;
            }
        """
    }
    
    style = styles.get(style_name, '')
    if kwargs:
        style = style.format(**kwargs)
    return style.strip()

class ColorButton(QPushButton):
    """A button that shows a color and allows picking a new color"""
    colorChanged = pyqtSignal(str)
    
    def __init__(self, color='#000000', parent=None):
        super().__init__(parent)
        self._color = color
        self.setFixedSize(30, 30)
        self.update_style()
        self.clicked.connect(self.choose_color)
        
    def update_style(self):
        style = f"""
            QPushButton {{
                background-color: {self._color};
                border: 1px solid #999999;
                border-radius: 4px;
            }}
            QPushButton:hover {{
                border: 2px solid #4a6fa5;
            }}
        """
        self.setStyleSheet(style.strip())
    
    @property
    def value(self):
        return self._color
        
    @value.setter
    def value(self, color):
        if color != self._color and QColor(color).isValid():
            self._color = color
            self.update_style()
            self.colorChanged.emit(color)
    
    def choose_color(self):
        color = QColorDialog.getColor(QColor(self._color), self, "Chọn màu")
        if color.isValid():
            self.value = color.name()

class SettingsDialog(QDialog):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.current_config = config.copy()
        self.object_widgets = {}
        self.setup_ui()
    
    def setup_ui(self):
        # Set window properties
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setMinimumSize(800, 600)
        self.setWindowTitle("Cài đặt hình nền")
        
        # Create main layout with modern styling
        main_widget = QWidget()
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create header
        header = QWidget()
        header.setStyleSheet("""
            background-color: #4a6fa5;
            padding: 15px;
            color: white;
            font-size: 16px;
            font-weight: bold;
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(15, 5, 15, 5)
        
        title = QLabel("Cài đặt hình nền")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        header_layout.addWidget(title)
        
        # Create scroll area with modern styling
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        scroll.setStyleSheet(get_style('scroll_area'))
        
        # Create container widget for scroll area
        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(20, 20, 20, 20)
        container_layout.setSpacing(15)
        
        # Add components to container
        self.setup_general_settings(container_layout)
        self.setup_object_settings(container_layout)
        
        # Add stretch to push content to the top
        container_layout.addStretch()
        
        # Set container as scroll area's widget
        scroll.setWidget(container)
        
        # Create button box with modern styling
        button_box = QDialogButtonBox()
        button_box.setStyleSheet(get_style('button_box'))
        
        # Add buttons
        ok_btn = button_box.addButton("Áp dụng", QDialogButtonBox.AcceptRole)
        cancel_btn = button_box.addButton("Hủy", QDialogButtonBox.RejectRole)
        
        # Connect signals
        ok_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        
        # Create main layout
        main_layout.addWidget(header)
        main_layout.addWidget(scroll)
        main_layout.addWidget(button_box)
        
        # Set main widget
        self.setLayout(main_layout)
        
        # Apply modern window style
        self.setStyleSheet("""
            QDialog {
                background-color: #f5f7fa;
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }
            QLabel {
                color: #333333;
            }
            """ + get_style('input_field') + """
            QPushButton {
                background-color: #4a6fa5;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 12px;
                min-width: 70px;
            }
            QPushButton:hover {
                background-color: #3a5a80;
            }
            QPushButton:pressed {
                background-color: #2c4a6b;
            }
        """)
    
    def setup_general_settings(self, parent_layout):
        """Setup UI for general settings"""
        # Create general settings group
        general_group = QGroupBox("Cài đặt chung")
        general_group.setStyleSheet(get_style('group_box'))
        general_layout = QFormLayout(general_group)
        
        # Background color
        bg_color = self.current_config.get('background_color', '#000000')
        self.background_color_btn = self.create_color_picker(
            "Màu nền", 
            bg_color,
            general_layout
        )
        
        # Add general settings to layout
        parent_layout.addWidget(general_group)
    
    def create_color_picker(self, label, default_color, parent_layout):
        """Create a color picker widget with label"""
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 5, 0, 5)
        layout.setSpacing(10)
        
        color_label = QLabel(f"{label}:")
        color_label.setStyleSheet("color: #444444;")
        
        color_btn = ColorButton(default_color)
        
        color_value = QLineEdit(default_color)
        color_value.setMaximumWidth(100)
        color_value.setStyleSheet(get_style('input_field'))
        
        # Connect signals
        def on_color_changed(color):
            color_value.setText(color)
            
        def on_text_changed(text):
            if QColor(text).isValid():
                color_btn.value = text
                
        color_btn.colorChanged.connect(on_color_changed)
        color_value.textChanged.connect(on_text_changed)
        
        # Add widgets to layout
        layout.addWidget(color_label)
        layout.addWidget(color_btn)
        layout.addWidget(color_value)
        layout.addStretch()
        
        # Add to parent layout
        parent_layout.addRow(container)
        
        return color_btn
    
    def setup_object_settings(self, parent_layout):
        """Setup UI for object settings"""
        # Create objects container
        objects_container = QWidget()
        objects_layout = QVBoxLayout(objects_container)
        objects_layout.setContentsMargins(0, 0, 0, 0)
        objects_layout.setSpacing(15)
        
        # Add section header
        section_header = QLabel("Đối tượng hiển thị")
        section_header.setStyleSheet(get_style('section_header'))
        
        # Get objects from config or create default ones
        objects = self.current_config.get('objects', {})
        if not objects:
            # Add default objects if none exist
            objects = {
                'clock': {
                    'type': 'text',
                    'text': '12:00:00',
                    'color': '#4a6fa5',
                    'size': 48,
                    'x': 50,
                    'y': 150,
                    'font': 'Arial'
                }
            }
            self.current_config['objects'] = objects
        
        # Create UI for each object
        for obj_name, obj_props in objects.items():
            # Create group for each object with modern styling
            group = QGroupBox(f"{obj_name.capitalize()}")
            group.setStyleSheet(get_style('group_box'))
            
            form_layout = QFormLayout(group)
            form_layout.setContentsMargins(15, 25, 15, 15)
            form_layout.setSpacing(12)
            form_layout.setLabelAlignment(Qt.AlignLeft)
            
            # Object type
            type_label = QLabel("Loại:")
            type_label.setStyleSheet("color: #555555; min-width: 100px;")
            type_value = QLabel(obj_props.get('type', 'text'))
            type_value.setStyleSheet("color: #333333;")
            form_layout.addRow(type_label, type_value)
            
            # Text content
            if 'text' in obj_props:
                text_edit = QLineEdit(obj_props['text'])
                text_edit.setStyleSheet(get_style('input_field'))
                text_edit.textChanged.connect(
                    lambda text, name=obj_name: self.update_object_prop(name, 'text', text)
                )
                text_label = QLabel("Nội dung:")
                text_label.setStyleSheet("color: #555555; min-width: 100px;")
                form_layout.addRow(text_label, text_edit)
                self.object_widgets[f"{obj_name}_text"] = text_edit
            
            # Color
            if 'color' in obj_props:
                color_btn = self.create_color_picker(
                    "Màu sắc",
                    obj_props['color'],
                    form_layout
                )
                self.object_widgets[f"{obj_name}_color"] = color_btn
            
            # Size
            if 'size' in obj_props:
                size_spin = QSpinBox()
                size_spin.setRange(8, 200)
                size_spin.setValue(obj_props['size'])
                size_spin.setStyleSheet(get_style('input_field'))
                size_spin.valueChanged.connect(
                    lambda value, name=obj_name: self.update_object_prop(name, 'size', value)
                )
                size_label = QLabel("Kích thước:")
                size_label.setStyleSheet("color: #555555; min-width: 100px;")
                form_layout.addRow(size_label, size_spin)
                self.object_widgets[f"{obj_name}_size"] = size_spin
            
            # Position
            if 'x' in obj_props and 'y' in obj_props:
                # X position spinbox
                x_spin = QSpinBox()
                x_spin.setRange(0, 1000)
                x_spin.setValue(obj_props['x'])
                x_spin.setMaximumWidth(70)
                x_spin.setStyleSheet(get_style('input_field'))
                x_spin.valueChanged.connect(
                    lambda value, name=obj_name: self.update_object_prop(name, 'x', value)
                )
                
                # Y position spinbox
                y_spin = QSpinBox()
                y_spin.setRange(0, 1000)
                y_spin.setValue(obj_props['y'])
                y_spin.setMaximumWidth(70)
                y_spin.setStyleSheet(get_style('input_field'))
                y_spin.valueChanged.connect(
                    lambda value, name=obj_name: self.update_object_prop(name, 'y', value)
                )
                
                # Position label
                pos_label = QLabel("Vị trí:")
                pos_label.setStyleSheet("color: #555555; min-width: 100px;")
                
                # Position layout
                pos_container = QWidget()
                pos_container_layout = QHBoxLayout(pos_container)
                pos_container_layout.setContentsMargins(0, 0, 0, 0)
                pos_container_layout.setSpacing(5)
                
                # X coordinate group
                x_widget = QWidget()
                x_layout = QHBoxLayout(x_widget)
                x_layout.setContentsMargins(0, 0, 0, 0)
                x_layout.addWidget(QLabel("X:"))
                x_layout.addWidget(x_spin)
                x_layout.addWidget(QLabel("px"))
                
                # Y coordinate group
                y_widget = QWidget()
                y_layout = QHBoxLayout(y_widget)
                y_layout.setContentsMargins(0, 0, 0, 0)
                y_layout.addWidget(QLabel("Y:"))
                y_layout.addWidget(y_spin)
                y_layout.addWidget(QLabel("px"))
                
                # Add to position container
                pos_container_layout.addWidget(x_widget)
                pos_container_layout.addWidget(y_widget)
                pos_container_layout.addStretch()
                
                form_layout.addRow(pos_label, pos_container)
                
                self.object_widgets[f"{obj_name}_x"] = x_spin
                self.object_widgets[f"{obj_name}_y"] = y_spin
            
            # Add object group to layout
            objects_layout.addWidget(group)
        
        # Add objects container to parent layout
        parent_layout.addWidget(section_header)
        parent_layout.addWidget(objects_container)
    
    def update_setting(self, key, value):
        """Update a setting in the config"""
        self.current_config[key] = value
    
    def update_object_prop(self, obj_name, prop, value):
        """Update an object's property in the config"""
        if 'objects' not in self.current_config:
            self.current_config['objects'] = {}
        if obj_name not in self.current_config['objects']:
            self.current_config['objects'][obj_name] = {}
        self.current_config['objects'][obj_name][prop] = value
    
    def choose_color_for_button(self, button):
        """Open color dialog to choose a color for the given button"""
        color = QColorDialog.getColor(QColor(button.value))
        if color.isValid():
            button.value = color.name()
            if hasattr(button, 'colorChanged'):
                button.colorChanged.emit(color.name())
    
    def update_color_btn(self, button, color):
        """Update the color button's color"""
        if QColor(color).isValid():
            button.value = color
    
    def get_config(self):
        """Get the current configuration"""
        return self.current_config

if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    dialog = SettingsDialog({
        "background_color": "#000000",
        "objects": {
            "clock": {
                "type": "text",
                "text": "12:00:00",
                "color": "#4a6fa5",
                "size": 48,
                "x": 50,
                "y": 150,
                "font": "Arial"
            }
        }
    })
    dialog.show()
    sys.exit(app.exec_())

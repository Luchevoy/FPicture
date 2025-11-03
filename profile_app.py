#!/usr/bin/env python3
"""
PySide Profile Application with Categories
A GUI application for managing personal data with categorization and navigation.
"""

import sys
import json
import os
from pathlib import Path
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QLineEdit, QPushButton, QFileDialog, QTreeWidget,
    QTreeWidgetItem, QStackedWidget, QFormLayout, QScrollArea,
    QDateEdit, QFrame, QSizePolicy
)
from PySide6.QtCore import Qt, QDate, QSize
from PySide6.QtGui import QPixmap, QIcon


class PhotoWidget(QWidget):
    """Widget for displaying and managing profile photo"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.photo_path = None
        self.is_collapsed = False
        self.init_ui()
        
    def init_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Toggle button
        self.toggle_btn = QPushButton("◀")
        self.toggle_btn.setFixedSize(30, 30)
        self.toggle_btn.clicked.connect(self.toggle_visibility)
        self.apply_button_style(self.toggle_btn)
        
        # Photo container
        self.photo_container = QFrame()
        self.photo_container.setFixedSize(280, 400)
        self.photo_container.setFrameShape(QFrame.Box)
        self.photo_container.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border: 2px solid #6a0dad;
                border-radius: 10px;
            }
        """)
        
        photo_layout = QVBoxLayout(self.photo_container)
        
        # Photo label
        self.photo_label = QLabel()
        self.photo_label.setFixedSize(260, 300)
        self.photo_label.setAlignment(Qt.AlignCenter)
        self.photo_label.setStyleSheet("""
            QLabel {
                background-color: #2d2d2d;
                border: 2px dashed #6a0dad;
                border-radius: 8px;
                color: #6a0dad;
                font-size: 48px;
            }
        """)
        self.photo_label.setText("+")
        self.photo_label.setCursor(Qt.PointingHandCursor)
        self.photo_label.mousePressEvent = self.load_photo
        
        # Delete button (hidden by default)
        self.delete_btn = QPushButton("×")
        self.delete_btn.setFixedSize(30, 30)
        self.delete_btn.clicked.connect(self.clear_photo)
        self.delete_btn.hide()
        self.apply_button_style(self.delete_btn, is_delete=True)
        
        # Add button
        self.add_btn = QPushButton("Загрузить фото")
        self.add_btn.clicked.connect(self.load_photo)
        self.apply_button_style(self.add_btn)
        
        photo_layout.addWidget(self.photo_label)
        photo_layout.addWidget(self.add_btn)
        
        # Layout for toggle and photo
        content_layout = QHBoxLayout()
        content_layout.addWidget(self.toggle_btn)
        content_layout.addWidget(self.photo_container)
        
        self.main_layout.addLayout(content_layout)
        
        # Position delete button
        self.delete_btn.setParent(self.photo_container)
        self.delete_btn.move(240, 10)
        
    def apply_button_style(self, button, is_delete=False):
        """Apply 3D style to buttons"""
        if is_delete:
            button.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #ff4444, stop:1 #cc0000);
                    color: white;
                    border: 2px solid #990000;
                    border-radius: 15px;
                    font-size: 20px;
                    font-weight: bold;
                    padding: 0px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #ff6666, stop:1 #ff0000);
                    border: 2px solid #ff0000;
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #cc0000, stop:1 #990000);
                    padding-top: 2px;
                    padding-left: 2px;
                }
            """)
        else:
            button.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #8b3edf, stop:1 #6a0dad);
                    color: white;
                    border: 2px solid #4b0082;
                    border-radius: 8px;
                    font-size: 14px;
                    font-weight: bold;
                    padding: 8px 16px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #9d4eff, stop:1 #7b1ebd);
                    border: 2px solid #6a0dad;
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #6a0dad, stop:1 #4b0082);
                    padding-top: 10px;
                    padding-left: 18px;
                }
            """)
    
    def load_photo(self, event=None):
        """Load photo from file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите фото",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        
        if file_path:
            self.photo_path = file_path
            pixmap = QPixmap(file_path)
            scaled_pixmap = pixmap.scaled(
                260, 300,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.photo_label.setPixmap(scaled_pixmap)
            self.photo_label.setText("")
            self.delete_btn.show()
            self.delete_btn.raise_()
    
    def clear_photo(self):
        """Clear the photo"""
        self.photo_path = None
        self.photo_label.clear()
        self.photo_label.setText("+")
        self.delete_btn.hide()
    
    def toggle_visibility(self):
        """Toggle photo panel visibility"""
        self.is_collapsed = not self.is_collapsed
        if self.is_collapsed:
            self.photo_container.hide()
            self.toggle_btn.setText("▶")
        else:
            self.photo_container.show()
            self.toggle_btn.setText("◀")
    
    def get_photo_path(self):
        """Get current photo path"""
        return self.photo_path
    
    def set_photo_path(self, path):
        """Set photo path and load it"""
        if path and os.path.exists(path):
            self.photo_path = path
            pixmap = QPixmap(path)
            scaled_pixmap = pixmap.scaled(
                260, 300,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.photo_label.setPixmap(scaled_pixmap)
            self.photo_label.setText("")
            self.delete_btn.show()
            self.delete_btn.raise_()


class CategoryPanel(QWidget):
    """Widget for displaying input fields for a category"""
    
    def __init__(self, category_name, fields, parent=None):
        super().__init__(parent)
        self.category_name = category_name
        self.fields = {}
        self.init_ui(fields)
    
    def init_ui(self, fields):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Title
        title = QLabel(self.category_name)
        title.setStyleSheet("""
            QLabel {
                color: #6a0dad;
                font-size: 24px;
                font-weight: bold;
                padding: 10px;
            }
        """)
        layout.addWidget(title)
        
        # Form
        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        for field_name, field_type in fields.items():
            label = QLabel(f"{field_name}:")
            label.setStyleSheet("""
                QLabel {
                    color: #ffffff;
                    font-size: 14px;
                    padding: 5px;
                }
            """)
            
            if field_type == "date":
                widget = QDateEdit()
                widget.setCalendarPopup(True)
                widget.setDate(QDate.currentDate())
                widget.setStyleSheet(self.get_input_style())
            else:
                widget = QLineEdit()
                widget.setStyleSheet(self.get_input_style())
            
            self.fields[field_name] = widget
            form_layout.addRow(label, widget)
        
        layout.addWidget(form_widget)
        layout.addStretch()
    
    def get_input_style(self):
        """Get input field style"""
        return """
            QLineEdit, QDateEdit {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 2px solid #6a0dad;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
                min-width: 300px;
            }
            QLineEdit:focus, QDateEdit:focus {
                border: 2px solid #8b3edf;
                background-color: #3d3d3d;
            }
        """
    
    def get_data(self):
        """Get data from all fields"""
        data = {}
        for field_name, widget in self.fields.items():
            if isinstance(widget, QDateEdit):
                data[field_name] = widget.date().toString("dd.MM.yyyy")
            else:
                data[field_name] = widget.text()
        return data
    
    def set_data(self, data):
        """Set data to all fields"""
        for field_name, value in data.items():
            if field_name in self.fields:
                widget = self.fields[field_name]
                if isinstance(widget, QDateEdit):
                    date = QDate.fromString(value, "dd.MM.yyyy")
                    if date.isValid():
                        widget.setDate(date)
                else:
                    widget.setText(value)


class ProfileApp(QMainWindow):
    """Main application window"""
    
    CATEGORIES = {
        "Личная информация": {
            "Фамилия": "text",
            "Имя": "text",
            "Отчество": "text",
            "Дата рождения": "date"
        },
        "Документы": {
            "СНИЛС": "text",
            "ИНН": "text",
            "Паспорт (серия)": "text",
            "Паспорт (номер)": "text"
        },
        "Контакты": {
            "Номер телефона": "text",
            "Адрес": "text"
        }
    }
    
    def __init__(self):
        super().__init__()
        self.data_file = Path.home() / ".fpicture_profile_data.json"
        self.category_panels = {}
        self.init_ui()
        self.load_data()
        
    def init_ui(self):
        """Initialize user interface"""
        self.setWindowTitle("FPicture - Профиль с категориями")
        self.setGeometry(100, 100, 1400, 800)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
        """)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # Left panel - Photo
        self.photo_widget = PhotoWidget()
        main_layout.addWidget(self.photo_widget)
        
        # Center panel - Data fields
        center_container = QWidget()
        center_container.setStyleSheet("""
            QWidget {
                background-color: #252525;
                border: 2px solid #6a0dad;
                border-radius: 10px;
            }
        """)
        center_layout = QVBoxLayout(center_container)
        center_layout.setContentsMargins(0, 0, 0, 0)
        
        # Stacked widget for category panels
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("QStackedWidget { border: none; }")
        
        for category_name, fields in self.CATEGORIES.items():
            panel = CategoryPanel(category_name, fields)
            self.category_panels[category_name] = panel
            self.stacked_widget.addWidget(panel)
        
        center_layout.addWidget(self.stacked_widget)
        
        # Save button
        save_btn = QPushButton("Сохранить данные")
        save_btn.clicked.connect(self.save_data)
        self.apply_button_style(save_btn)
        center_layout.addWidget(save_btn)
        
        main_layout.addWidget(center_container, stretch=1)
        
        # Right panel - Navigation tree
        right_container = QWidget()
        right_container.setFixedWidth(300)
        right_container.setStyleSheet("""
            QWidget {
                background-color: #252525;
                border: 2px solid #6a0dad;
                border-radius: 10px;
            }
        """)
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(10, 10, 10, 10)
        
        nav_title = QLabel("Категории")
        nav_title.setStyleSheet("""
            QLabel {
                color: #6a0dad;
                font-size: 18px;
                font-weight: bold;
                padding: 10px;
            }
        """)
        right_layout.addWidget(nav_title)
        
        # Tree widget
        self.tree_widget = QTreeWidget()
        self.tree_widget.setHeaderHidden(True)
        self.tree_widget.setStyleSheet("""
            QTreeWidget {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 2px solid #6a0dad;
                border-radius: 8px;
                font-size: 14px;
                padding: 5px;
            }
            QTreeWidget::item {
                padding: 8px;
                border-radius: 4px;
            }
            QTreeWidget::item:hover {
                background-color: #3d3d3d;
            }
            QTreeWidget::item:selected {
                background-color: #6a0dad;
                color: white;
            }
            QTreeWidget::branch:has-children:!has-siblings:closed,
            QTreeWidget::branch:closed:has-children:has-siblings {
                image: url(none);
            }
            QTreeWidget::branch:open:has-children:!has-siblings,
            QTreeWidget::branch:open:has-children:has-siblings {
                image: url(none);
            }
        """)
        
        # Add categories to tree
        for idx, category_name in enumerate(self.CATEGORIES.keys()):
            item = QTreeWidgetItem([category_name])
            item.setData(0, Qt.UserRole, idx)
            self.tree_widget.addTopLevelItem(item)
        
        self.tree_widget.itemClicked.connect(self.on_category_clicked)
        self.tree_widget.setCurrentItem(self.tree_widget.topLevelItem(0))
        
        right_layout.addWidget(self.tree_widget)
        
        main_layout.addWidget(right_container)
    
    def apply_button_style(self, button):
        """Apply 3D style to buttons"""
        button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #8b3edf, stop:1 #6a0dad);
                color: white;
                border: 2px solid #4b0082;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                padding: 12px 24px;
                min-height: 40px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #9d4eff, stop:1 #7b1ebd);
                border: 2px solid #6a0dad;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6a0dad, stop:1 #4b0082);
                padding-top: 14px;
                padding-left: 26px;
            }
        """)
    
    def on_category_clicked(self, item, column):
        """Handle category selection"""
        index = item.data(0, Qt.UserRole)
        self.stacked_widget.setCurrentIndex(index)
    
    def save_data(self):
        """Save all data to JSON file"""
        data = {
            "photo": self.photo_widget.get_photo_path(),
            "categories": {}
        }
        
        for category_name, panel in self.category_panels.items():
            data["categories"][category_name] = panel.get_data()
        
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            # Show success message in window title briefly
            original_title = self.windowTitle()
            self.setWindowTitle("✓ Данные сохранены")
            QApplication.processEvents()
            
            # Reset title after 2 seconds
            from PySide6.QtCore import QTimer
            QTimer.singleShot(2000, lambda: self.setWindowTitle(original_title))
            
        except Exception as e:
            self.setWindowTitle(f"Ошибка сохранения: {str(e)}")
    
    def load_data(self):
        """Load data from JSON file"""
        if not self.data_file.exists():
            return
        
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Load photo
            if data.get("photo"):
                self.photo_widget.set_photo_path(data["photo"])
            
            # Load category data
            for category_name, category_data in data.get("categories", {}).items():
                if category_name in self.category_panels:
                    self.category_panels[category_name].set_data(category_data)
        
        except Exception as e:
            self.setWindowTitle(f"Ошибка загрузки: {str(e)}")


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    window = ProfileApp()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

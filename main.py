#!/usr/bin/env python3
"""
FPicture - PySide GUI application for managing photo and personal information
"""
import sys
import json
import os
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFileDialog, QFrame
)
from PySide6.QtCore import Qt, QSize, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QPixmap, QPalette, QColor, QIcon


class PhotoWidget(QLabel):
    """Widget for displaying and managing photo"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 400)
        self.setMaximumSize(400, 500)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("""
            QLabel {
                background-color: #1a1a1a;
                border: 2px solid #8b5cf6;
                border-radius: 8px;
                color: #8b5cf6;
                font-size: 14px;
                padding: 20px;
            }
        """)
        self.setText("Click 'Load Photo'\nto add an image")
        self.setScaledContents(False)
        self._photo_path = None
    
    def set_photo(self, photo_path):
        """Set and display photo"""
        if photo_path and os.path.exists(photo_path):
            pixmap = QPixmap(photo_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    self.size(),
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
                self.setPixmap(scaled_pixmap)
                self._photo_path = photo_path
                return True
        return False
    
    def get_photo_path(self):
        """Get current photo path"""
        return self._photo_path
    
    def clear_photo(self):
        """Clear the photo"""
        self.clear()
        self.setText("Click 'Load Photo'\nto add an image")
        self._photo_path = None
    
    def resizeEvent(self, event):
        """Handle resize event to rescale photo"""
        super().resizeEvent(event)
        if self._photo_path and os.path.exists(self._photo_path):
            self.set_photo(self._photo_path)


class CollapsibleFrame(QFrame):
    """Collapsible frame with toggle button"""
    
    def __init__(self, title="", parent=None):
        super().__init__(parent)
        self._is_collapsed = False
        
        self.setStyleSheet("""
            QFrame {
                background-color: #1a1a1a;
                border: 2px solid #8b5cf6;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # Header with toggle button
        header_layout = QHBoxLayout()
        header_layout.setSpacing(10)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("""
            QLabel {
                color: #8b5cf6;
                font-size: 16px;
                font-weight: bold;
                background: transparent;
                border: none;
                padding: 0px;
            }
        """)
        
        self.toggle_button = QPushButton("▼")
        self.toggle_button.setFixedSize(30, 30)
        self.toggle_button.setStyleSheet("""
            QPushButton {
                background-color: #8b5cf6;
                color: #000000;
                border: none;
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #a78bfa;
            }
            QPushButton:pressed {
                background-color: #7c3aed;
            }
        """)
        self.toggle_button.clicked.connect(self.toggle_content)
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.toggle_button)
        
        main_layout.addLayout(header_layout)
        
        # Content area
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setSpacing(10)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        
        main_layout.addWidget(self.content_widget)
    
    def add_content_widget(self, widget):
        """Add widget to content area"""
        self.content_layout.addWidget(widget)
    
    def toggle_content(self):
        """Toggle content visibility"""
        self._is_collapsed = not self._is_collapsed
        
        if self._is_collapsed:
            self.content_widget.hide()
            self.toggle_button.setText("►")
        else:
            self.content_widget.show()
            self.toggle_button.setText("▼")
    
    def is_collapsed(self):
        """Check if content is collapsed"""
        return self._is_collapsed


class FPictureMainWindow(QMainWindow):
    """Main application window"""
    
    DATA_FILE = "fpicture_data.json"
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FPicture")
        self.setMinimumSize(800, 600)
        
        # Set dark palette with purple accents
        self.setup_palette()
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Left side - Photo section
        left_layout = QVBoxLayout()
        left_layout.setSpacing(15)
        
        self.photo_widget = PhotoWidget()
        left_layout.addWidget(self.photo_widget)
        
        # Photo controls
        photo_controls_layout = QHBoxLayout()
        
        self.load_photo_btn = QPushButton("Load Photo")
        self.load_photo_btn.setStyleSheet(self._get_button_style())
        self.load_photo_btn.clicked.connect(self.load_photo)
        
        self.clear_photo_btn = QPushButton("Clear Photo")
        self.clear_photo_btn.setStyleSheet(self._get_button_style())
        self.clear_photo_btn.clicked.connect(self.clear_photo)
        
        photo_controls_layout.addWidget(self.load_photo_btn)
        photo_controls_layout.addWidget(self.clear_photo_btn)
        
        left_layout.addLayout(photo_controls_layout)
        left_layout.addStretch()
        
        main_layout.addLayout(left_layout, 1)
        
        # Right side - Personal info section
        right_layout = QVBoxLayout()
        right_layout.setSpacing(15)
        
        # Collapsible frame for personal info
        self.info_frame = CollapsibleFrame("Personal Information")
        
        # Create input fields
        self.surname_input = self._create_input_field("Surname:")
        self.name_input = self._create_input_field("First Name:")
        self.patronymic_input = self._create_input_field("Patronymic:")
        
        # Add inputs to collapsible frame
        self.info_frame.add_content_widget(self.surname_input)
        self.info_frame.add_content_widget(self.name_input)
        self.info_frame.add_content_widget(self.patronymic_input)
        
        right_layout.addWidget(self.info_frame)
        
        # Save button
        self.save_btn = QPushButton("Save Data")
        self.save_btn.setStyleSheet(self._get_button_style(primary=True))
        self.save_btn.clicked.connect(self.save_data)
        right_layout.addWidget(self.save_btn)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #8b5cf6;
                font-size: 12px;
                font-style: italic;
                background: transparent;
                border: none;
            }
        """)
        self.status_label.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(self.status_label)
        
        right_layout.addStretch()
        
        main_layout.addLayout(right_layout, 1)
        
        # Load saved data
        self.load_data()
        
        # Connect input fields to auto-save (optional)
        self.surname_input.findChild(QLineEdit).textChanged.connect(
            lambda: self.set_status("Unsaved changes")
        )
        self.name_input.findChild(QLineEdit).textChanged.connect(
            lambda: self.set_status("Unsaved changes")
        )
        self.patronymic_input.findChild(QLineEdit).textChanged.connect(
            lambda: self.set_status("Unsaved changes")
        )
    
    def setup_palette(self):
        """Setup dark palette with purple accents"""
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(0, 0, 0))
        palette.setColor(QPalette.WindowText, QColor(139, 92, 246))
        palette.setColor(QPalette.Base, QColor(26, 26, 26))
        palette.setColor(QPalette.AlternateBase, QColor(0, 0, 0))
        palette.setColor(QPalette.ToolTipBase, QColor(139, 92, 246))
        palette.setColor(QPalette.ToolTipText, QColor(255, 255, 255))
        palette.setColor(QPalette.Text, QColor(255, 255, 255))
        palette.setColor(QPalette.Button, QColor(139, 92, 246))
        palette.setColor(QPalette.ButtonText, QColor(255, 255, 255))
        palette.setColor(QPalette.BrightText, QColor(139, 92, 246))
        palette.setColor(QPalette.Link, QColor(139, 92, 246))
        palette.setColor(QPalette.Highlight, QColor(139, 92, 246))
        palette.setColor(QPalette.HighlightedText, QColor(0, 0, 0))
        self.setPalette(palette)
    
    def _create_input_field(self, label_text):
        """Create a labeled input field"""
        widget = QWidget()
        widget.setStyleSheet("background: transparent; border: none;")
        layout = QVBoxLayout(widget)
        layout.setSpacing(5)
        layout.setContentsMargins(0, 0, 0, 0)
        
        label = QLabel(label_text)
        label.setStyleSheet("""
            QLabel {
                color: #8b5cf6;
                font-size: 14px;
                font-weight: bold;
                background: transparent;
                border: none;
            }
        """)
        
        line_edit = QLineEdit()
        line_edit.setStyleSheet("""
            QLineEdit {
                background-color: #2a2a2a;
                color: #ffffff;
                border: 2px solid #8b5cf6;
                border-radius: 4px;
                padding: 8px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #a78bfa;
                background-color: #333333;
            }
        """)
        
        layout.addWidget(label)
        layout.addWidget(line_edit)
        
        return widget
    
    def _get_button_style(self, primary=False):
        """Get button stylesheet"""
        if primary:
            return """
                QPushButton {
                    background-color: #8b5cf6;
                    color: #000000;
                    border: none;
                    border-radius: 6px;
                    padding: 12px;
                    font-size: 14px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #a78bfa;
                }
                QPushButton:pressed {
                    background-color: #7c3aed;
                }
            """
        else:
            return """
                QPushButton {
                    background-color: #2a2a2a;
                    color: #8b5cf6;
                    border: 2px solid #8b5cf6;
                    border-radius: 6px;
                    padding: 10px;
                    font-size: 13px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #3a3a3a;
                    border-color: #a78bfa;
                    color: #a78bfa;
                }
                QPushButton:pressed {
                    background-color: #8b5cf6;
                    color: #000000;
                }
            """
    
    def load_photo(self):
        """Load photo from file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Photo",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        
        if file_path:
            if self.photo_widget.set_photo(file_path):
                self.set_status("Photo loaded successfully", 3000)
            else:
                self.set_status("Failed to load photo", 3000)
    
    def clear_photo(self):
        """Clear the photo"""
        self.photo_widget.clear_photo()
        self.set_status("Photo cleared", 3000)
    
    def get_input_value(self, widget):
        """Get value from input widget"""
        line_edit = widget.findChild(QLineEdit)
        return line_edit.text() if line_edit else ""
    
    def set_input_value(self, widget, value):
        """Set value to input widget"""
        line_edit = widget.findChild(QLineEdit)
        if line_edit:
            line_edit.setText(value)
    
    def save_data(self):
        """Save data to JSON file"""
        data = {
            "surname": self.get_input_value(self.surname_input),
            "name": self.get_input_value(self.name_input),
            "patronymic": self.get_input_value(self.patronymic_input),
            "photo_path": self.photo_widget.get_photo_path(),
            "is_collapsed": self.info_frame.is_collapsed()
        }
        
        try:
            with open(self.DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            self.set_status("Data saved successfully!", 3000)
        except Exception as e:
            self.set_status(f"Error saving data: {str(e)}", 5000)
    
    def load_data(self):
        """Load data from JSON file"""
        if not os.path.exists(self.DATA_FILE):
            return
        
        try:
            with open(self.DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.set_input_value(self.surname_input, data.get("surname", ""))
            self.set_input_value(self.name_input, data.get("name", ""))
            self.set_input_value(self.patronymic_input, data.get("patronymic", ""))
            
            photo_path = data.get("photo_path")
            if photo_path:
                self.photo_widget.set_photo(photo_path)
            
            if data.get("is_collapsed", False):
                self.info_frame.toggle_content()
            
            self.set_status("Data loaded successfully", 3000)
        except Exception as e:
            self.set_status(f"Error loading data: {str(e)}", 5000)
    
    def set_status(self, message, timeout=0):
        """Set status message"""
        self.status_label.setText(message)
        if timeout > 0:
            from PySide6.QtCore import QTimer
            QTimer.singleShot(timeout, lambda: self.status_label.setText(""))
    
    def closeEvent(self, event):
        """Handle window close event - auto-save data"""
        self.save_data()
        event.accept()


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("FPicture")
    
    window = FPictureMainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

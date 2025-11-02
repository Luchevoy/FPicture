import sys
import json
import os
from pathlib import Path
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFileDialog, QTreeWidget,
    QTreeWidgetItem, QStackedWidget, QFormLayout, QDateEdit,
    QScrollArea, QSplitter, QFrame
)
from PySide6.QtCore import Qt, QDate, QSize
from PySide6.QtGui import QPixmap, QIcon


class DataStorage:
    def __init__(self, filename="profile_data.json"):
        self.filename = filename
        self.data = self.load()

    def load(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading data: {e}")
                return self._default_data()
        return self._default_data()

    def _default_data(self):
        return {
            "photo_path": "",
            "personal_info": {
                "surname": "",
                "first_name": "",
                "patronymic": "",
                "birth_date": ""
            },
            "documents": {
                "snils": "",
                "inn": "",
                "passport_series": "",
                "passport_number": ""
            },
            "contacts": {
                "phone": "",
                "address": ""
            }
        }

    def save(self):
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving data: {e}")

    def get(self, *keys):
        value = self.data
        for key in keys:
            value = value.get(key, "")
        return value

    def set(self, value, *keys):
        data = self.data
        for key in keys[:-1]:
            data = data[key]
        data[keys[-1]] = value
        self.save()


class PhotoWidget(QWidget):
    def __init__(self, storage):
        super().__init__()
        self.storage = storage
        self.photo_path = storage.get("photo_path")
        self.is_visible = True
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        self.toggle_button = QPushButton("◀")
        self.toggle_button.setFixedSize(30, 30)
        self.toggle_button.clicked.connect(self.toggle_visibility)
        self.toggle_button.setStyleSheet(self._get_button_style())

        self.photo_container = QFrame()
        self.photo_container.setFrameStyle(QFrame.Box)
        self.photo_container.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border: 2px solid #6a1b9a;
                border-radius: 10px;
            }
        """)

        photo_layout = QVBoxLayout()
        
        self.photo_label = QLabel()
        self.photo_label.setFixedSize(250, 300)
        self.photo_label.setAlignment(Qt.AlignCenter)
        self.photo_label.setStyleSheet("""
            QLabel {
                background-color: #2d2d30;
                border: 2px dashed #6a1b9a;
                border-radius: 10px;
                color: #9c27b0;
                font-size: 48px;
            }
        """)
        
        if self.photo_path and os.path.exists(self.photo_path):
            self.set_photo(self.photo_path)
        else:
            self.photo_label.setText("+")
            self.photo_label.setCursor(Qt.PointingHandCursor)
        
        self.photo_label.mousePressEvent = lambda e: self.upload_photo()

        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.clear_button = QPushButton("×")
        self.clear_button.setFixedSize(35, 35)
        self.clear_button.clicked.connect(self.clear_photo)
        self.clear_button.setStyleSheet(self._get_clear_button_style())
        button_layout.addWidget(self.clear_button)

        photo_layout.addWidget(self.photo_label)
        photo_layout.addLayout(button_layout)
        self.photo_container.setLayout(photo_layout)

        layout.addWidget(self.toggle_button)
        layout.addWidget(self.photo_container)
        layout.addStretch()

        self.setLayout(layout)
        self.setFixedWidth(280)

    def toggle_visibility(self):
        self.is_visible = not self.is_visible
        self.photo_container.setVisible(self.is_visible)
        self.toggle_button.setText("◀" if self.is_visible else "▶")

    def upload_photo(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите фотографию", "",
            "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if file_path:
            self.set_photo(file_path)
            self.storage.set(file_path, "photo_path")

    def set_photo(self, path):
        pixmap = QPixmap(path)
        if not pixmap.isNull():
            self.photo_path = path
            scaled_pixmap = pixmap.scaled(
                self.photo_label.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.photo_label.setPixmap(scaled_pixmap)
            self.photo_label.setText("")
            self.photo_label.setStyleSheet("""
                QLabel {
                    background-color: #2d2d30;
                    border: 2px solid #6a1b9a;
                    border-radius: 10px;
                }
            """)

    def clear_photo(self):
        self.photo_path = ""
        self.photo_label.clear()
        self.photo_label.setText("+")
        self.photo_label.setStyleSheet("""
            QLabel {
                background-color: #2d2d30;
                border: 2px dashed #6a1b9a;
                border-radius: 10px;
                color: #9c27b0;
                font-size: 48px;
            }
        """)
        self.storage.set("", "photo_path")

    def _get_button_style(self):
        return """
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #7b1fa2, stop:0.5 #6a1b9a, stop:1 #4a148c);
                color: white;
                border: 2px solid #9c27b0;
                border-radius: 5px;
                font-weight: bold;
                font-size: 14px;
                padding: 5px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #9c27b0, stop:0.5 #7b1fa2, stop:1 #6a1b9a);
                border: 2px solid #ba68c8;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #4a148c, stop:0.5 #6a1b9a, stop:1 #7b1fa2);
                border: 2px solid #7b1fa2;
            }
        """

    def _get_clear_button_style(self):
        return """
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #d32f2f, stop:0.5 #c62828, stop:1 #b71c1c);
                color: white;
                border: 2px solid #e53935;
                border-radius: 17px;
                font-weight: bold;
                font-size: 20px;
                padding: 0px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #e53935, stop:0.5 #d32f2f, stop:1 #c62828);
                border: 2px solid #ef5350;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #b71c1c, stop:0.5 #c62828, stop:1 #d32f2f);
                border: 2px solid #c62828;
            }
        """


class CategoryWidget(QWidget):
    def __init__(self, storage, category_key, fields):
        super().__init__()
        self.storage = storage
        self.category_key = category_key
        self.fields = fields
        self.field_widgets = {}
        self.init_ui()

    def init_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #1e1e1e;
            }
        """)

        container = QWidget()
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setContentsMargins(20, 20, 20, 20)

        for field_key, field_label in self.fields.items():
            if field_key == "birth_date":
                widget = QDateEdit()
                widget.setCalendarPopup(True)
                widget.setDisplayFormat("dd.MM.yyyy")
                saved_date = self.storage.get(self.category_key, field_key)
                if saved_date:
                    try:
                        date_parts = saved_date.split('.')
                        widget.setDate(QDate(int(date_parts[2]), int(date_parts[1]), int(date_parts[0])))
                    except:
                        widget.setDate(QDate.currentDate())
                else:
                    widget.setDate(QDate.currentDate())
                widget.dateChanged.connect(
                    lambda date, fk=field_key: self.save_field(fk, date.toString("dd.MM.yyyy"))
                )
                widget.setStyleSheet(self._get_input_style())
            else:
                widget = QLineEdit()
                widget.setText(self.storage.get(self.category_key, field_key))
                widget.textChanged.connect(
                    lambda text, fk=field_key: self.save_field(fk, text)
                )
                widget.setStyleSheet(self._get_input_style())

            label = QLabel(field_label)
            label.setStyleSheet("""
                QLabel {
                    color: #9c27b0;
                    font-size: 14px;
                    font-weight: bold;
                }
            """)

            self.field_widgets[field_key] = widget
            form_layout.addRow(label, widget)

        container.setLayout(form_layout)
        container.setStyleSheet("background-color: #1e1e1e;")
        scroll.setWidget(container)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)
        self.setLayout(main_layout)

    def save_field(self, field_key, value):
        self.storage.set(value, self.category_key, field_key)

    def _get_input_style(self):
        return """
            QLineEdit, QDateEdit {
                background-color: #2d2d30;
                border: 2px solid #3e3e42;
                border-radius: 5px;
                padding: 8px;
                color: #cccccc;
                font-size: 13px;
                min-height: 25px;
            }
            QLineEdit:focus, QDateEdit:focus {
                border: 2px solid #6a1b9a;
                background-color: #252526;
            }
            QDateEdit::drop-down {
                border: none;
                background: #6a1b9a;
                width: 25px;
                border-top-right-radius: 3px;
                border-bottom-right-radius: 3px;
            }
            QDateEdit::down-arrow {
                image: url(none);
                border: none;
                width: 0px;
            }
        """


class NavigationTree(QTreeWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.init_ui()

    def init_ui(self):
        self.setHeaderHidden(True)
        self.setFixedWidth(250)
        self.itemClicked.connect(self.on_item_clicked)
        
        self.setStyleSheet("""
            QTreeWidget {
                background-color: #252526;
                border: 2px solid #6a1b9a;
                border-radius: 10px;
                color: #cccccc;
                font-size: 14px;
                outline: none;
            }
            QTreeWidget::item {
                padding: 8px;
                border-radius: 5px;
                margin: 2px;
            }
            QTreeWidget::item:hover {
                background-color: #2a2d2e;
                color: #ba68c8;
            }
            QTreeWidget::item:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6a1b9a, stop:1 #9c27b0);
                color: white;
                font-weight: bold;
            }
            QTreeWidget::branch {
                background-color: #252526;
            }
            QTreeWidget::branch:has-children:closed {
                image: url(none);
                border: none;
            }
            QTreeWidget::branch:has-children:open {
                image: url(none);
                border: none;
            }
        """)

        categories = [
            ("Личная информация", 0, "👤"),
            ("Документы", 1, "📄"),
            ("Контакты", 2, "📞")
        ]

        for name, index, icon in categories:
            item = QTreeWidgetItem([f"{icon}  {name}"])
            item.setData(0, Qt.UserRole, index)
            self.addTopLevelItem(item)

        self.setCurrentItem(self.topLevelItem(0))

    def on_item_clicked(self, item):
        index = item.data(0, Qt.UserRole)
        if index is not None:
            self.stacked_widget.setCurrentIndex(index)


class ProfileApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.storage = DataStorage()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("FPicture - Профиль")
        self.setMinimumSize(1200, 700)
        self.resize(1400, 800)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout()
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(10, 10, 10, 10)

        self.photo_widget = PhotoWidget(self.storage)
        main_layout.addWidget(self.photo_widget)

        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("""
            QStackedWidget {
                background-color: #1e1e1e;
                border: 2px solid #6a1b9a;
                border-radius: 10px;
            }
        """)

        personal_info_fields = {
            "surname": "Фамилия:",
            "first_name": "Имя:",
            "patronymic": "Отчество:",
            "birth_date": "Дата рождения:"
        }
        personal_info_widget = CategoryWidget(
            self.storage, "personal_info", personal_info_fields
        )
        self.stacked_widget.addWidget(personal_info_widget)

        documents_fields = {
            "snils": "СНИЛС:",
            "inn": "ИНН:",
            "passport_series": "Серия паспорта:",
            "passport_number": "Номер паспорта:"
        }
        documents_widget = CategoryWidget(
            self.storage, "documents", documents_fields
        )
        self.stacked_widget.addWidget(documents_widget)

        contacts_fields = {
            "phone": "Номер телефона:",
            "address": "Адрес:"
        }
        contacts_widget = CategoryWidget(
            self.storage, "contacts", contacts_fields
        )
        self.stacked_widget.addWidget(contacts_widget)

        main_layout.addWidget(self.stacked_widget, 1)

        self.nav_tree = NavigationTree(self.stacked_widget)
        main_layout.addWidget(self.nav_tree)

        central_widget.setLayout(main_layout)


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    window = ProfileApp()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

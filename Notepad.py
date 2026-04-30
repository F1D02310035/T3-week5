from PySide6.QtWidgets import (QApplication, QMainWindow, QTextEdit, QFileDialog, QFontDialog, QLabel, QStatusBar, QToolBar, QMessageBox, QDialog, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout)
from datetime import datetime
import sys

class FindReplaceDialog(QDialog):
    def __init__(self, editor, parent=None):
        super().__init__(parent)
        self.editor = editor
        self.setWindowTitle("Find & Replace")
        self.resize(400, 150)

        self.find_input = QLineEdit()
        self.replace_input = QLineEdit()

        btn_find = QPushButton("Find Next")
        btn_replace = QPushButton("Replace")
        btn_replace_all = QPushButton("Replace All")

        btn_find.clicked.connect(self.find_next)
        btn_replace.clicked.connect(self.replace_one)
        btn_replace_all.clicked.connect(self.replace_all)

        layout = QVBoxLayout()

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Find:"))
        row1.addWidget(self.find_input)

        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Replace:"))
        row2.addWidget(self.replace_input)

        row3 = QHBoxLayout()
        row3.addWidget(btn_find)
        row3.addWidget(btn_replace)
        row3.addWidget(btn_replace_all)

        layout.addLayout(row1)
        layout.addLayout(row2)
        layout.addLayout(row3)

        self.setLayout(layout)

    def find_next(self):
        keyword = self.find_input.text()
        if not keyword:
            return

        found = self.editor.find(keyword)
        if not found:
            cursor = self.editor.textCursor()
            cursor.setPosition(0)
            self.editor.setTextCursor(cursor)
            self.editor.find(keyword)

    def replace_one(self):
        keyword = self.find_input.text()
        replacement = self.replace_input.text()

        cursor = self.editor.textCursor()

        if not cursor.hasSelection():
            self.find_next()
            cursor = self.editor.textCursor()

        if cursor.hasSelection():
            cursor.insertText(replacement)

        self.find_next()

    def replace_all(self):
        keyword = self.find_input.text()
        replacement = self.replace_input.text()

        if not keyword:
            return

        text = self.editor.toPlainText()
        self.editor.setPlainText(text.replace(keyword, replacement))


class Notepad(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("NotepadKu")
        self.resize(900, 650)

        self.editor = QTextEdit()
        self.setCentralWidget(self.editor)

        self.editor.textChanged.connect(self.perubahan)
        self.editor.textChanged.connect(self.update_status)

        # status bar
        self.status = QStatusBar()
        self.setStatusBar(self.status)

        self.lbl_info = QLabel("Baris: 1 | Kata: 0 | Karakter: 0")
        self.status.addWidget(self.lbl_info)

        self.create_menu()
        self.create_toolbar()
        self.apply_style()


    def create_menu(self):
        mb = self.menuBar()

        # FILE
        file_menu = mb.addMenu("File")

        file_menu.addAction("New").triggered.connect(self.new_file)
        file_menu.addAction("Open").triggered.connect(self.open_file)
        file_menu.addAction("Save").triggered.connect(self.save_file)
        file_menu.addAction("Save As").triggered.connect(self.save_file_as)

        edit_menu = mb.addMenu("Edit")

        edit_menu.addAction("Undo").triggered.connect(self.editor.undo)
        edit_menu.addAction("Redo").triggered.connect(self.editor.redo)
        edit_menu.addSeparator()

        edit_menu.addAction("Cut").triggered.connect(self.editor.cut)
        edit_menu.addAction("Copy").triggered.connect(self.editor.copy)
        edit_menu.addAction("Paste").triggered.connect(self.editor.paste)
        edit_menu.addSeparator()

        edit_menu.addAction("Select All").triggered.connect(self.editor.selectAll)

        act_find = edit_menu.addAction("Find & Replace")
        act_find.setShortcut("Ctrl+F")
        act_find.triggered.connect(self.show_find)

        format_menu = mb.addMenu("Format")

        format_menu.addAction("Font").triggered.connect(self.pilih_font)
        format_menu.addAction("Word Wrap").triggered.connect(self.toggle_wrap)

        help_menu = mb.addMenu("Help")
        help_menu.addAction("About").triggered.connect(self.show_about)

    def create_toolbar(self):
        tb = self.addToolBar("Toolbar")

        tb.addAction("New").triggered.connect(self.new_file)
        tb.addAction("Open").triggered.connect(self.open_file)
        tb.addAction("Save").triggered.connect(self.save_file)

        tb.addSeparator()

        tb.addAction("Cut").triggered.connect(self.editor.cut)
        tb.addAction("Copy").triggered.connect(self.editor.copy)
        tb.addAction("Paste").triggered.connect(self.editor.paste)

        tb.addSeparator()

        tb.addAction("Find").triggered.connect(self.show_find)

    def new_file(self):
        self.editor.clear()
        self.setWindowTitle("NotepadKu")

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Buka File", "", "Text Files (*.txt);;All Files (*)"
        )

        if path:
            with open(path, "r", encoding="utf-8") as f:
                self.editor.setPlainText(f.read())

    def save_file(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Save File", "", "Text Files (*.txt);;All Files (*)"
        )

        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.editor.toPlainText())
            self.setWindowTitle("NotepadKu")

    def save_file_as(self):
        self.save_file()

    def pilih_font(self):
        ok, font = QFontDialog.getFont(self.editor.font(), self)
        if ok:
            self.editor.setFont(font)

    def toggle_wrap(self):
        if self.editor.lineWrapMode() == QTextEdit.WidgetWidth:
            self.editor.setLineWrapMode(QTextEdit.NoWrap)
        else:
            self.editor.setLineWrapMode(QTextEdit.WidgetWidth)

    def show_find(self):
        self.dialog = FindReplaceDialog(self.editor, self)
        self.dialog.show()

    def update_status(self):
        text = self.editor.toPlainText()
        lines = text.count("\n") + 1
        chars = len(text)
        words = len(text.split()) if text.strip() else 0
        time = datetime.now().strftime("%d/%m/%Y %H:%M")

        self.lbl_info.setText(
            f"Baris: {lines} | Kata: {words} | Karakter: {chars} | {time}"
        )

    def perubahan(self):
        if not self.windowTitle().endswith("*"):
            self.setWindowTitle(self.windowTitle() + "*")

    def closeEvent(self, event):
        reply = QMessageBox.question(
            self,
            "Keluar",
            "Apakah kamu yakin mau keluar?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()

    def show_about(self):
        QMessageBox.about(
            self,
            "About",
            "NotepadKu\nDikembangkan menggunakan PySide6"
        )

    def apply_style(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #fff0f5;
            }
            QTextEdit {
                background-color: #fff5f8;
                color: #5a3e4b;
                font-size: 11pt;
                border: 2px solid #ffb6c1;
                padding: 10px;
            }
            QMenuBar {
                background-color: #ffb6c1;
                color: #5a3e4b;
            }
            QMenu {
                background-color: #fff0f5;
            }
            QToolBar {
                background-color: #ffc8d5;
            }
            QStatusBar {
                background-color: #ffb6c1;
            }
        """)


app = QApplication(sys.argv)
window = Notepad()
window.show()
sys.exit(app.exec())
import sys
import json
import os
import socket
import threading
import time
import importlib.util
from urllib.parse import quote_plus
from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QTabWidget,
    QToolBar,
    QLineEdit,
    QPushButton,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QInputDialog,
)
from PyQt6.QtWebEngineWidgets import QWebEngineView


BYTEWEB_HOST = "127.0.0.1"
BYTEWEB_PORT = 5000
BYTEWEB_HOME = f"http://{BYTEWEB_HOST}:{BYTEWEB_PORT}"
BYTEWEB_SEARCH = f"http://{BYTEWEB_HOST}:{BYTEWEB_PORT}/?q="
BOOKMARKS_FILE = "byteser_bookmarks.json"


def resource_path(filename):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, filename)


def wait_for_port(host, port, timeout=15.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.2)
            if sock.connect_ex((host, port)) == 0:
                return True
        time.sleep(0.1)
    return False


def start_byteweb_server():
    app_path = resource_path(os.path.join("ByteWeb", "app.py"))
    if not os.path.exists(app_path):
        return
    byteweb_dir = os.path.dirname(app_path)
    if byteweb_dir not in sys.path:
        sys.path.insert(0, byteweb_dir)
    spec = importlib.util.spec_from_file_location("byteweb_app", app_path)
    if spec and spec.loader:
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        flask_app = getattr(module, "app", None)
        if flask_app is not None:
            flask_app.run(
                host=BYTEWEB_HOST,
                port=BYTEWEB_PORT,
                debug=False,
                use_reloader=False,
            )


class ByteserWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Byteser")
        self.resize(1024, 720)
        icon_path = resource_path("logo.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #C0C0C0;
                color: #000000;
                font-family: "MS Sans Serif", Arial, sans-serif;
                font-size: 12px;
            }
            QToolBar {
                background-color: #C0C0C0;
                border-top: 2px solid #FFFFFF;
                border-left: 2px solid #FFFFFF;
                border-right: 2px solid #808080;
                border-bottom: 2px solid #808080;
                spacing: 3px;
                padding: 3px;
            }
            QPushButton {
                background-color: #C0C0C0;
                border-top: 2px solid #FFFFFF;
                border-left: 2px solid #FFFFFF;
                border-right: 2px solid #808080;
                border-bottom: 2px solid #808080;
                padding: 3px 8px;
                min-width: 24px;
            }
            QPushButton:pressed {
                border-top: 2px solid #808080;
                border-left: 2px solid #808080;
                border-right: 2px solid #FFFFFF;
                border-bottom: 2px solid #FFFFFF;
                padding: 4px 7px 2px 9px;
            }
            QLineEdit {
                background-color: #FFFFFF;
                color: #000000;
                border-top: 2px solid #808080;
                border-left: 2px solid #808080;
                border-right: 2px solid #FFFFFF;
                border-bottom: 2px solid #FFFFFF;
                padding: 3px 5px;
            }
            QTabWidget::pane {
                border-top: 2px solid #FFFFFF;
                border-left: 2px solid #FFFFFF;
                border-right: 2px solid #808080;
                border-bottom: 2px solid #808080;
                background-color: #C0C0C0;
            }
            QTabBar::tab {
                background-color: #C0C0C0;
                border-top: 2px solid #FFFFFF;
                border-left: 2px solid #FFFFFF;
                border-right: 2px solid #808080;
                padding: 4px 10px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #DFDFDF;
                font-weight: bold;
            }
        """)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(2, 2, 2, 2)
        main_layout.setSpacing(2)

        nav_bar = QToolBar("Navigation")
        nav_bar.setMovable(False)
        self.addToolBar(nav_bar)

        self.back_btn = QPushButton("<")
        self.back_btn.clicked.connect(self.go_back)
        nav_bar.addWidget(self.back_btn)

        self.forward_btn = QPushButton(">")
        self.forward_btn.clicked.connect(self.go_forward)
        nav_bar.addWidget(self.forward_btn)

        self.reload_btn = QPushButton("Reload")
        self.reload_btn.clicked.connect(self.reload_page)
        nav_bar.addWidget(self.reload_btn)

        self.home_btn = QPushButton("ByteWeb")
        self.home_btn.clicked.connect(self.go_home)
        nav_bar.addWidget(self.home_btn)

        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Search ByteWeb or enter URL...")
        self.url_bar.returnPressed.connect(self.navigate_from_bar)
        nav_bar.addWidget(self.url_bar)

        self.go_btn = QPushButton("Go")
        self.go_btn.clicked.connect(self.navigate_from_bar)
        nav_bar.addWidget(self.go_btn)

        self.new_tab_btn = QPushButton("+ Tab")
        self.new_tab_btn.clicked.connect(lambda: self.add_new_tab(BYTEWEB_HOME))
        nav_bar.addWidget(self.new_tab_btn)

        self.bookmark_bar_widget = QWidget()
        self.bookmark_layout = QHBoxLayout(self.bookmark_bar_widget)
        self.bookmark_layout.setContentsMargins(4, 2, 4, 2)
        self.bookmark_layout.setSpacing(4)

        add_bm_btn = QPushButton("+ Bookmark")
        add_bm_btn.clicked.connect(self.save_current_bookmark)
        self.bookmark_layout.addWidget(add_bm_btn)
        self.bookmark_layout.addStretch()
        main_layout.addWidget(self.bookmark_bar_widget)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.sync_url_bar)
        main_layout.addWidget(self.tabs)

        self.load_bookmarks()
        self.add_new_tab(BYTEWEB_HOME)

    def current_view(self):
        widget = self.tabs.currentWidget()
        if isinstance(widget, QWebEngineView):
            return widget
        return None

    def add_new_tab(self, url_str):
        view = QWebEngineView()
        view.setUrl(QUrl(url_str))
        index = self.tabs.addTab(view, "ByteWeb")
        self.tabs.setCurrentIndex(index)

        view.titleChanged.connect(
            lambda title, v=view: self.update_tab_title(v, title)
        )
        view.urlChanged.connect(
            lambda qurl, v=view: self.update_url_if_active(v, qurl)
        )

    def close_tab(self, index):
        if self.tabs.count() > 1:
            self.tabs.removeTab(index)
        else:
            view = self.current_view()
            if view:
                view.setUrl(QUrl(BYTEWEB_HOME))

    def update_tab_title(self, view, title):
        idx = self.tabs.indexOf(view)
        if idx != -1 and title:
            self.tabs.setTabText(idx, title[:22])

    def update_url_if_active(self, view, qurl):
        if view is self.current_view():
            self.url_bar.setText(qurl.toString())

    def sync_url_bar(self, index):
        view = self.current_view()
        if view:
            self.url_bar.setText(view.url().toString())

    def navigate_from_bar(self):
        text = self.url_bar.text().strip()
        if not text:
            return
        if text.startswith("http://") or text.startswith("https://"):
            target = text
        elif "." in text and " " not in text:
            target = "http://" + text
        else:
            target = BYTEWEB_SEARCH + quote_plus(text)

        view = self.current_view()
        if view:
            view.setUrl(QUrl(target))

    def go_back(self):
        view = self.current_view()
        if view:
            view.back()

    def go_forward(self):
        view = self.current_view()
        if view:
            view.forward()

    def reload_page(self):
        view = self.current_view()
        if view:
            view.reload()

    def go_home(self):
        view = self.current_view()
        if view:
            view.setUrl(QUrl(BYTEWEB_HOME))

    def load_bookmarks(self):
        default_bookmarks = [
            {"title": "ByteWeb", "url": BYTEWEB_HOME},
        ]
        bookmarks = default_bookmarks
        if os.path.exists(BOOKMARKS_FILE):
            try:
                with open(BOOKMARKS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list) and data:
                        bookmarks = data
            except Exception:
                bookmarks = default_bookmarks

        while self.bookmark_layout.count() > 2:
            item = self.bookmark_layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()

        for bm in bookmarks:
            btn = QPushButton(bm.get("title", "Link"))
            target_url = bm.get("url", BYTEWEB_HOME)
            btn.clicked.connect(lambda checked=False, u=target_url: self.open_in_current_tab(u))
            self.bookmark_layout.insertWidget(self.bookmark_layout.count() - 1, btn)

    def open_in_current_tab(self, url_str):
        view = self.current_view()
        if view:
            view.setUrl(QUrl(url_str))

    def save_current_bookmark(self):
        view = self.current_view()
        if not view:
            return
        current_url = view.url().toString()
        default_name = view.title() or current_url
        name, ok = QInputDialog.getText(self, "Save Bookmark", "Name:", text=default_name)
        if not ok or not name.strip():
            return

        bookmarks = []
        if os.path.exists(BOOKMARKS_FILE):
            try:
                with open(BOOKMARKS_FILE, "r", encoding="utf-8") as f:
                    bookmarks = json.load(f)
            except Exception:
                bookmarks = []

        bookmarks.append({"title": name.strip(), "url": current_url})
        with open(BOOKMARKS_FILE, "w", encoding="utf-8") as f:
            json.dump(bookmarks, f, indent=2, ensure_ascii=False)

        self.load_bookmarks()


def main():
    server_thread = threading.Thread(target=start_byteweb_server, daemon=True)
    server_thread.start()
    wait_for_port(BYTEWEB_HOST, BYTEWEB_PORT)

    app = QApplication(sys.argv)
    window = ByteserWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
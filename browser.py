import sys
import json
import os
from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QToolBar, QLineEdit,
    QTabWidget, QPushButton
)
from PyQt6.QtWebEngineWidgets import QWebEngineView

STYLE_90S = """
QMainWindow {
    background-color: #c0c0c0;
}
QToolBar {
    background-color: #c0c0c0;
    border-top: 2px solid #ffffff;
    border-left: 2px solid #ffffff;
    border-right: 2px solid #808080;
    border-bottom: 2px solid #808080;
    spacing: 4px;
    padding: 3px;
}
QPushButton {
    background-color: #c0c0c0;
    border-top: 2px solid #ffffff;
    border-left: 2px solid #ffffff;
    border-right: 2px solid #404040;
    border-bottom: 2px solid #404040;
    padding: 3px 8px;
    font-family: "MS Sans Serif", Tahoma, sans-serif;
    font-size: 12px;
    color: #000000;
}
QPushButton:pressed {
    border-top: 2px solid #404040;
    border-left: 2px solid #404040;
    border-right: 2px solid #ffffff;
    border-bottom: 2px solid #ffffff;
}
QLineEdit {
    background-color: #ffffff;
    border-top: 2px solid #404040;
    border-left: 2px solid #404040;
    border-right: 2px solid #ffffff;
    border-bottom: 2px solid #ffffff;
    padding: 3px 5px;
    font-family: "Courier New", monospace;
    font-size: 12px;
    color: #000000;
}
QTabWidget::pane {
    border: 2px solid #808080;
}
QTabBar::tab {
    background-color: #c0c0c0;
    border-top: 2px solid #ffffff;
    border-left: 2px solid #ffffff;
    border-right: 2px solid #404040;
    padding: 4px 10px;
    font-family: "MS Sans Serif", Tahoma, sans-serif;
    font-size: 11px;
}
QTabBar::tab:selected {
    background-color: #dfdfdf;
    font-weight: bold;
}
"""

BOOKMARK_FILE = "byteser_bookmarks.json"

def resource_path(relative_path):
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

class Byteser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Byteser")
        self.resize(1024, 700)
        self.setStyleSheet(STYLE_90S)

        for icon_name in ("logo.png", "Byteser logo.svg"):
            full_icon = resource_path(icon_name)
            if os.path.exists(full_icon):
                self.setWindowIcon(QIcon(full_icon))
                break

        self.bookmarks = self.load_bookmarks()

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.current_tab_changed)
        self.setCentralWidget(self.tabs)

        navbar = QToolBar("Navigation")
        navbar.setMovable(False)
        self.addToolBar(navbar)

        btn_back = QPushButton("<")
        btn_back.clicked.connect(lambda: self.current_browser().back())
        navbar.addWidget(btn_back)

        btn_forward = QPushButton(">")
        btn_forward.clicked.connect(lambda: self.current_browser().forward())
        navbar.addWidget(btn_forward)

        btn_reload = QPushButton("Reload")
        btn_reload.clicked.connect(lambda: self.current_browser().reload())
        navbar.addWidget(btn_reload)

        btn_home = QPushButton("Home")
        btn_home.clicked.connect(self.navigate_home)
        navbar.addWidget(btn_home)

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        navbar.addWidget(self.url_bar)

        btn_bookmark = QPushButton("+ Star")
        btn_bookmark.clicked.connect(self.add_bookmark)
        navbar.addWidget(btn_bookmark)

        btn_new_tab = QPushButton("+ Tab")
        btn_new_tab.clicked.connect(lambda: self.add_new_tab())
        navbar.addWidget(btn_new_tab)

        self.addToolBarBreak()
        self.bookmark_bar = QToolBar("Bookmarks")
        self.bookmark_bar.setMovable(False)
        self.addToolBar(self.bookmark_bar)
        self.render_bookmarks()

        self.add_new_tab(QUrl("https://www.google.com"), "Google")

    def load_bookmarks(self):
        if os.path.exists(BOOKMARK_FILE):
            with open(BOOKMARK_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return [
            {"title": "Google", "url": "https://www.google.com"},
            {"title": "GitHub", "url": "https://github.com"},
            {"title": "YouTube", "url": "https://www.youtube.com"}
        ]

    def save_bookmarks(self):
        with open(BOOKMARK_FILE, "w", encoding="utf-8") as f:
            json.dump(self.bookmarks, f, ensure_ascii=False, indent=2)

    def render_bookmarks(self):
        self.bookmark_bar.clear()
        for item in self.bookmarks:
            btn = QPushButton(item["title"][:12])
            btn.clicked.connect(lambda _, u=item["url"]: self.current_browser().setUrl(QUrl(u)))
            self.bookmark_bar.addWidget(btn)

    def add_bookmark(self):
        url = self.current_browser().url().toString()
        title = self.current_browser().page().title() or url
        for b in self.bookmarks:
            if b["url"] == url:
                return
        self.bookmarks.append({"title": title, "url": url})
        self.save_bookmarks()
        self.render_bookmarks()

    def add_new_tab(self, qurl=None, label="New Tab"):
        if qurl is None:
            qurl = QUrl("https://www.google.com")

        browser = QWebEngineView()
        browser.setUrl(qurl)

        i = self.tabs.addTab(browser, label)
        self.tabs.setCurrentIndex(i)

        browser.urlChanged.connect(lambda q, b=browser: self.update_urlbar(q, b))
        browser.loadFinished.connect(lambda _, i=i, b=browser: self.tabs.setTabText(i, b.page().title()[:15]))

    def close_tab(self, i):
        if self.tabs.count() < 2:
            return
        self.tabs.removeTab(i)

    def current_browser(self):
        return self.tabs.currentWidget()

    def navigate_home(self):
        self.current_browser().setUrl(QUrl("https://www.google.com"))

    def navigate_to_url(self):
        text = self.url_bar.text().strip()
        if not text:
            return
        if "." in text and " " not in text:
            if not text.startswith(("http://", "https://")):
                text = "https://" + text
            url = QUrl(text)
        else:
            url = QUrl(f"https://www.google.com/search?q={text}")
        self.current_browser().setUrl(url)

    def update_urlbar(self, q, browser=None):
        if browser != self.current_browser():
            return
        self.url_bar.setText(q.toString())
        self.url_bar.setCursorPosition(0)

    def current_tab_changed(self, i):
        qurl = self.current_browser().url()
        self.update_urlbar(qurl, self.current_browser())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Byteser()
    window.show()
    sys.exit(app.exec())

<<<<<<< HEAD
import sys
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, quote
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QToolBar, QLineEdit,
    QPushButton, QScrollArea, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel
)

STYLE_90S = """
QMainWindow, QWidget {
    background-color: #c0c0c0;
    font-family: "MS Sans Serif", Tahoma, sans-serif;
    font-size: 12px;
    color: #000000;
}
QToolBar {
    background-color: #c0c0c0;
    border-top: 2px solid #ffffff;
    border-left: 2px solid #ffffff;
    border-right: 2px solid #808080;
    border-bottom: 2px solid #808080;
    spacing: 4px;
    padding: 4px;
}
QPushButton {
    background-color: #c0c0c0;
    border-top: 2px solid #ffffff;
    border-left: 2px solid #ffffff;
    border-right: 2px solid #404040;
    border-bottom: 2px solid #404040;
    padding: 3px 8px;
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
    padding: 3px 6px;
    font-family: "Courier New", monospace;
}
QScrollArea {
    background-color: #ffffff;
    border-top: 2px solid #404040;
    border-left: 2px solid #404040;
    border-right: 2px solid #ffffff;
    border-bottom: 2px solid #ffffff;
}
"""

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

class ByteWeb(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ByteWeb 1.0")
        self.resize(960, 680)
        self.setStyleSheet(STYLE_90S)

        self.history = []
        self.history_index = -1

        navbar = QToolBar()
        navbar.setMovable(False)
        self.addToolBar(navbar)

        btn_back = QPushButton("<")
        btn_back.clicked.connect(self.go_back)
        navbar.addWidget(btn_back)

        btn_forward = QPushButton(">")
        btn_forward.clicked.connect(self.go_forward)
        navbar.addWidget(btn_forward)

        btn_reload = QPushButton("Reload")
        btn_reload.clicked.connect(self.reload_page)
        navbar.addWidget(btn_reload)

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.on_enter_url)
        navbar.addWidget(self.url_bar)

        btn_go = QPushButton("Go")
        btn_go.clicked.connect(self.on_enter_url)
        navbar.addWidget(btn_go)

        self.addToolBarBreak()
        quick_bar = QToolBar()
        quick_bar.setMovable(False)
        self.addToolBar(quick_bar)

        for name, link in [
            ("DuckDuckGo Lite", "https://lite.duckduckgo.com/lite/"),
            ("Bing", "https://www.bing.com"),
            ("Yahoo", "https://search.yahoo.com"),
            ("Wikipedia", "https://en.wikipedia.org/wiki/Main_Page")
        ]:
            b = QPushButton(name)
            b.clicked.connect(lambda _, u=link: self.load_url(u))
            quick_bar.addWidget(b)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.setCentralWidget(self.scroll)

        self.page_container = QWidget()
        self.page_container.setStyleSheet("background-color: #ffffff;")
        self.page_layout = QVBoxLayout(self.page_container)
        self.page_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll.setWidget(self.page_container)

        self.load_url("https://lite.duckduckgo.com/lite/")

    def clear_page(self):
        while self.page_layout.count():
            item = self.page_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def on_enter_url(self):
        text = self.url_bar.text().strip()
        if not text:
            return
        if "." in text and " " not in text:
            if not text.startswith(("http://", "https://")):
                text = "https://" + text
            self.load_url(text)
        else:
            self.load_url(f"https://lite.duckduckgo.com/lite/?q={quote(text)}")

    def load_url(self, url, add_history=True):
        self.url_bar.setText(url)
        self.clear_page()

        try:
            resp = requests.get(url, headers=HEADERS, timeout=10)
            resp.encoding = resp.apparent_encoding or "utf-8"
            final_url = resp.url
            self.url_bar.setText(final_url)

            if add_history:
                self.history = self.history[:self.history_index + 1]
                self.history.append(final_url)
                self.history_index += 1

            self.render_html(resp.text, final_url)
        except Exception as e:
            err = QLabel(f"Failed to load page: {e}")
            err.setStyleSheet("color: red; font-weight: bold; background: #ffffff;")
            self.page_layout.addWidget(err)

    def render_html(self, html, base_url):
        soup = BeautifulSoup(html, "html.parser")
        for bad in soup(["script", "style", "noscript", "meta", "svg"]):
            bad.decompose()

        title_tag = soup.find("title")
        if title_tag and title_tag.get_text(strip=True):
            self.setWindowTitle(f"{title_tag.get_text(strip=True)} - ByteWeb")

        for form in soup.find_all("form"):
            text_inputs = form.find_all("input", {"type": ["text", "search", None]})
            if not text_inputs:
                continue
            action = urljoin(base_url, form.get("action", ""))
            method = form.get("method", "get").lower()
            input_name = text_inputs[0].get("name", "q")

            row = QWidget()
            row.setStyleSheet("background: #ffffff;")
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(0, 4, 0, 4)

            box = QLineEdit()
            box.setPlaceholderText(f"Search / Input ({input_name})")
            submit_btn = QPushButton("Submit")

            def handle_submit(_, b=box, act=action, m=method, key=input_name):
                val = b.text().strip()
                if not val:
                    return
                if m == "post":
                    self.post_form(act, {key: val})
                else:
                    sep = "&" if "?" in act else "?"
                    self.load_url(f"{act}{sep}{quote(key)}={quote(val)}")

            box.returnPressed.connect(handle_submit)
            submit_btn.clicked.connect(handle_submit)

            row_layout.addWidget(box)
            row_layout.addWidget(submit_btn)
            self.page_layout.addWidget(row)

        count = 0
        for tag in soup.find_all(["h1", "h2", "h3", "p", "li", "a"]):
            if count > 250:
                break
            text = " ".join(tag.get_text(" ", strip=True).split())
            if not text:
                continue

            if tag.name == "a" and tag.get("href"):
                href = urljoin(base_url, tag["href"])
                if not href.startswith(("http://", "https://")):
                    continue
                link_lbl = QLabel(f'<a href="{href}">{text[:120]}</a>')
                link_lbl.setWordWrap(True)
                link_lbl.setStyleSheet("background: #ffffff; padding: 2px 0;")
                link_lbl.linkActivated.connect(lambda u: self.load_url(u))
                self.page_layout.addWidget(link_lbl)
                count += 1
            elif tag.name in ("h1", "h2", "h3"):
                size = 18 if tag.name == "h1" else (15 if tag.name == "h2" else 13)
                lbl = QLabel(text)
                lbl.setWordWrap(True)
                lbl.setStyleSheet(f"background: #ffffff; font-size: {size}px; font-weight: bold; margin-top: 6px;")
                self.page_layout.addWidget(lbl)
                count += 1
            elif tag.name in ("p", "li") and not tag.find("a"):
                lbl = QLabel(text)
                lbl.setWordWrap(True)
                lbl.setStyleSheet("background: #ffffff; font-size: 12px;")
                self.page_layout.addWidget(lbl)
                count += 1

    def post_form(self, url, data):
        self.clear_page()
        try:
            resp = requests.post(url, data=data, headers=HEADERS, timeout=10)
            resp.encoding = resp.apparent_encoding or "utf-8"
            self.url_bar.setText(resp.url)
            self.render_html(resp.text, resp.url)
        except Exception as e:
            err = QLabel(f"Form error: {e}")
            err.setStyleSheet("color: red; background: #ffffff;")
            self.page_layout.addWidget(err)

    def go_back(self):
        if self.history_index > 0:
            self.history_index -= 1
            self.load_url(self.history[self.history_index], add_history=False)

    def go_forward(self):
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            self.load_url(self.history[self.history_index], add_history=False)

    def reload_page(self):
        if 0 <= self.history_index < len(self.history):
            self.load_url(self.history[self.history_index], add_history=False)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ByteWeb()
    window.show()
    sys.exit(app.exec())
=======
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
>>>>>>> ee5e44985efb5b82214a0cb3898bcc1c80de5503

# Byteser

A retro 1990s-styled desktop web browser built with Python and PyQt6, bundled with **ByteWeb** (Run by Google)— an integrated local search engine.

## Features

- **Retro 90s Interface:** Classic Windows 95/98 beveled 3D borders and toolbar styling.
- **Built-in ByteWeb Search Engine:** Automatically starts a local Flask + SQLite search server (`127.0.0.1:5000`) in the background upon launch.
- **Multi-Tab Browsing:** Open, switch, and close multiple tabs with automatic title synchronization.
- **Smart Address Bar:** Navigates directly to URLs or queries ByteWeb automatically.
- **Local Bookmarks:** Save and manage favorite links in `byteser_bookmarks.json`.
- **Standalone Windows Executable:** Packages the browser and ByteWeb engine into a single `Byteser.exe`.

## Project Structure

```text
Byteser/
├── browser.py
├── logo.png
├── index.html
├── byteser_bookmarks.json
├── ByteWeb/
│   ├── app.py
│   ├── byteweb.db
│   └── templates/
│       └── index.html
└── README.md

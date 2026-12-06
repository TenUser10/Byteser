import sqlite3
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote
from flask import Flask, request, render_template, redirect, url_for

app = Flask(__name__)
DB_PATH = "byteweb.db"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS pages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            url TEXT UNIQUE,
            snippet TEXT
        )
    """)
    seed_data = [
        ("GitHub", "https://github.com", "Code hosting, Git repositories, open source projects, and developer tools."),
        ("Python Documentation", "https://docs.python.org/3/", "Official Python language reference, standard library, and tutorials."),
        ("MDN Web Docs", "https://developer.mozilla.org/", "Documentation for HTML, CSS, JavaScript, and web APIs."),
        ("Wikipedia", "https://www.wikipedia.org/", "Free encyclopedia with articles across science, history, and technology.")
    ]
    for item in seed_data:
        c.execute("INSERT OR IGNORE INTO pages (title, url, snippet) VALUES (?, ?, ?)", item)
    conn.commit()
    conn.close()

def index_url(target_url):
    if not target_url.startswith(("http://", "https://")):
        target_url = "https://" + target_url
    resp = requests.get(target_url, headers=HEADERS, timeout=8)
    resp.encoding = resp.apparent_encoding or "utf-8"
    soup = BeautifulSoup(resp.text, "html.parser")
    for bad in soup(["script", "style", "noscript"]):
        bad.decompose()
    title = soup.title.get_text(" ", strip=True) if soup.title else target_url
    text = " ".join(soup.get_text(" ", strip=True).split())
    snippet = text[:220] if text else target_url
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT OR REPLACE INTO pages (title, url, snippet)
        VALUES (?, ?, ?)
    """, (title[:120], resp.url, snippet))
    conn.commit()
    conn.close()

def search_local(query):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    like = f"%{query}%"
    c.execute("""
        SELECT title, url, snippet FROM pages
        WHERE title LIKE ? OR snippet LIKE ? OR url LIKE ?
        ORDER BY CASE WHEN title LIKE ? THEN 1 ELSE 2 END, id DESC
    """, (like, like, like, like))
    rows = c.fetchall()
    conn.close()
    return [{"title": r[0], "url": r[1], "snippet": r[2]} for r in rows]

@app.route("/", methods=["GET"])
def home():
    q = request.args.get("q", "").strip()
    results = search_local(q) if q else []
    return render_template("index.html", q=q, results=results)

@app.route("/add", methods=["POST"])
def add_site():
    site_url = request.form.get("url", "").strip()
    if site_url:
        try:
            index_url(site_url)
        except Exception:
            pass
    return redirect(url_for("home"))

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
    app.run(host="0.0.0.0", port=port)

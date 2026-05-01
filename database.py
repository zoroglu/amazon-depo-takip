import sqlite3
import os

DB_PATH = os.getenv("DB_PATH", "tracker.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS keywords (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            keyword    TEXT UNIQUE NOT NULL,
            active     INTEGER DEFAULT 1,
            added_at   TEXT DEFAULT (datetime('now'))
        );

        -- Daha önce bildirim gönderilen ürünler (tekrar bildirim gönderme)
        CREATE TABLE IF NOT EXISTS notified_products (
            asin       TEXT PRIMARY KEY,
            keyword_id INTEGER,
            title      TEXT,
            price      TEXT,
            url        TEXT,
            seen_at    TEXT DEFAULT (datetime('now'))
        );
    """)
    conn.commit()
    conn.close()


# ── Keywords ──────────────────────────────────────────────────────

def add_keyword(keyword: str) -> bool:
    try:
        conn = get_conn()
        conn.execute("INSERT INTO keywords (keyword) VALUES (?)", (keyword,))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False  # zaten var


def remove_keyword(kid: int) -> bool:
    conn = get_conn()
    c = conn.execute("DELETE FROM keywords WHERE id = ?", (kid,))
    conn.commit()
    conn.close()
    return c.rowcount > 0


def get_keywords() -> list[dict]:
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM keywords WHERE active = 1 ORDER BY id"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Notified products ─────────────────────────────────────────────

def is_notified(asin: str) -> bool:
    conn = get_conn()
    row = conn.execute(
        "SELECT 1 FROM notified_products WHERE asin = ?", (asin,)
    ).fetchone()
    conn.close()
    return row is not None


def mark_notified(asin: str, keyword_id: int, title: str, price: str, url: str):
    conn = get_conn()
    conn.execute(
        "INSERT OR IGNORE INTO notified_products (asin, keyword_id, title, price, url) "
        "VALUES (?, ?, ?, ?, ?)",
        (asin, keyword_id, title, price, url),
    )
    conn.commit()
    conn.close()


def get_notified_for_keyword(keyword_id: int, limit: int = 20) -> list[dict]:
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM notified_products WHERE keyword_id = ? "
        "ORDER BY seen_at DESC LIMIT ?",
        (keyword_id, limit),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

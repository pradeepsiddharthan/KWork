import sqlite3
from contextlib import contextmanager

DB_PATH = "books.db"

@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    with get_conn() as c:
        c.execute("""
        CREATE TABLE IF NOT EXISTS books (
          book_id TEXT PRIMARY KEY,
          title TEXT,
          author TEXT,
          source_path TEXT,
          kind TEXT,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )""")
        c.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          book_id TEXT,
          chapter TEXT,
          page_from INTEGER,
          page_to INTEGER,
          text TEXT
        )""")
        c.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts
        USING fts5(book_id, chapter, page_from, page_to, text, content='chunks', content_rowid='id');
        """)
        c.execute("""
        CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN
          INSERT INTO chunks_fts(rowid, book_id, chapter, page_from, page_to, text)
          VALUES (new.id, new.book_id, new.chapter, new.page_from, new.page_to, new.text);
        END;""")
        c.execute("""
        CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN
          INSERT INTO chunks_fts(chunks_fts, rowid, book_id, chapter, page_from, page_to, text)
          VALUES('delete', old.id, old.book_id, old.chapter, old_page_from, old.page_to, old.text);
        END;""")
        c.execute("""
        CREATE TRIGGER IF NOT EXISTS chunks_au AFTER UPDATE ON chunks BEGIN
          INSERT INTO chunks_fts(chunks_fts, rowid, book_id, chapter, page_from, page_to, text)
          VALUES('delete', old.id, old.book_id, old.chapter, old.page_from, old.page_to, old.text);
          INSERT INTO chunks_fts(rowid, book_id, chapter, page_from, page_to, text)
          VALUES (new.id, new.book_id, new.chapter, new.page_from, new.page_to, new.text);
        END;""")

if __name__ == "__main__":
    init_db()
    print("DB ready:", DB_PATH)

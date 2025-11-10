import os, uuid
from db import init_db, get_conn
from utils.parsing_pdf import extract_pdf_pages
from utils.parsing_epub import extract_epub_sections
from utils.chunking import chunk_pages

def ingest(book_path, title=None, author=None):
    init_db()
    ext = os.path.splitext(book_path)[1].lower()
    if ext not in (".pdf", ".epub"):
        raise ValueError("Only .pdf or .epub supported")
    kind = "pdf" if ext == ".pdf" else "epub"
    book_id = str(uuid.uuid4())

    if kind == "pdf":
        pages = extract_pdf_pages(book_path)
    else:
        pages = extract_epub_sections(book_path)

    chunks = chunk_pages(pages, max_chars=1200, overlap_sents=1)

    with get_conn() as c:
        c.execute("INSERT INTO books (book_id, title, author, source_path, kind) VALUES (?,?,?,?,?)",
                  (book_id, title or os.path.basename(book_path), author or "", os.path.abspath(book_path), kind))
        for ch in chunks:
            c.execute("""INSERT INTO chunks (book_id, chapter, page_from, page_to, text)
                         VALUES (?,?,?,?,?)""", (book_id, ch["chapter"], ch["page_from"], ch["page_to"], ch["text"]))

    print(f"INGESTED: {title or os.path.basename(book_path)} as book_id={book_id}, chunks={len(chunks)}")
    return book_id

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("path", help="path to .pdf or .epub")
    ap.add_argument("--title", default=None)
    ap.add_argument("--author", default=None)
    args = ap.parse_args()
    ingest(args.path, args.title, args.author)

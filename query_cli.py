from db import get_conn

def search(book_id, query, k=5):
    with get_conn() as c:
        rows = c.execute("""
        SELECT rowid, highlight(chunks_fts, 4, '[', ']') AS hl_text,
               book_id, chapter, page_from, page_to
        FROM chunks_fts
        WHERE chunks_fts MATCH ? AND book_id=?
        ORDER BY rank
        LIMIT ?;
        """, (query, book_id, k)).fetchall()
    return rows

if __name__ == "__main__":
    import argparse, textwrap
    ap = argparse.ArgumentParser()
    ap.add_argument("--book_id", required=True)
    ap.add_argument("query")
    ap.add_argument("--k", type=int, default=5)
    args = ap.parse_args()

    hits = search(args.book_id, args.query, args.k)
    for i, r in enumerate(hits, 1):
        print(f"\n[{i}] pages {r['page_from']}-{r['page_to']} | chapter: {r['chapter'] or '-'}")
        print(textwrap.fill(r["hl_text"], width=100))

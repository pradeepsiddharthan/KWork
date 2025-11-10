from fastapi import FastAPI, UploadFile, Form
from fastapi.responses import JSONResponse
import uuid, os, logging
from ingest import ingest
from query_cli import search
from db import init_db

app = FastAPI(title="Book Reader API")
logging.basicConfig(level=logging.INFO)

@app.on_event("startup")
def _startup():
    init_db()
    try:
        import nltk
        nltk.data.find("tokenizers/punkt")
    except LookupError:
        import nltk
        nltk.download("punkt")

@app.post("/ingest")
async def upload_book(file: UploadFile, title: str = Form(None), author: str = Form(None)):
    path = f"/tmp/{uuid.uuid4()}_{file.filename}"
    with open(path, "wb") as f:
        f.write(await file.read())
    book_id = ingest(path, title, author)
    return {"status": "ok", "book_id": book_id, "message": f"Ingested {title or file.filename}"}

@app.get("/search")
async def ask(book_id: str, q: str, k: int = 3):
    results = search(book_id, q, k=k)
    return JSONResponse([
        {"page_from": r["page_from"], "page_to": r["page_to"], "chapter": r["chapter"], "excerpt": r["hl_text"]}
        for r in results
    ])

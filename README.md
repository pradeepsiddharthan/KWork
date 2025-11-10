# Book Agent (Render-ready)

This is a minimal backend that can:
- Ingest a PDF/EPUB
- Parse into chunks with page references
- Full-text search with citations
- Serve HTTP endpoints (`/ingest`, `/search`) via FastAPI

## Local run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python db.py
uvicorn main:app --reload --port 8000
```

## Endpoints

### Ingest
```
POST /ingest (multipart/form-data)
  file: PDF or EPUB file
  title: optional
  author: optional
```

### Search
```
GET /search?book_id=<id>&q=<query>
```

Find `book_id` in your server logs after ingest or extend the code to return it.

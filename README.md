# DocMind

DocMind is a PDF research assistant built with retrieval-augmented generation (RAG). Upload a PDF, retrieve semantically relevant passages, and ask questions grounded in the indexed document text.

## Features

- PDF upload with file-type and size checks
- Page-aware text extraction using PyMuPDF
- Overlapping text chunks
- Local semantic embeddings using Sentence Transformers
- Persistent vector search with FAISS
- Question answering grounded in retrieved passages
- Source references containing document names and page numbers
- Optional OpenAI answer generation
- MCP tools for listing and searching indexed documents

## Architecture

```text
PDF
 │
 ▼
PyMuPDF text extraction
 │
 ▼
Page-aware chunking
 │
 ▼
Sentence Transformers embeddings
 │
 ▼
FAISS vector index ───────► semantic retrieval
                                  │
                                  ▼
                         retrieved passages
                                  │
                    ┌─────────────┴─────────────┐
                    ▼                           ▼
             retrieval-only              OpenAI answer
             (no API key)                 (optional)
                    │                           │
                    └─────────────┬─────────────┘
                                  ▼
                         answer + citations

MCP clients ──► list_indexed_documents / search_documents
```

## Requirements

- Python 3.11 or newer
- A machine with enough memory to load the embedding model
- An OpenAI API key only if you want generated answers (retrieval works without it)

The first run downloads the configured Sentence Transformers model. PDF files and the FAISS index are stored locally in the configured data directory.

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/Amarjeet91530/DocMind.git
cd DocMind
```

### 2. Create a virtual environment

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

To enable generated answers, add your own OpenAI key to `.env`:

```text
OPENAI_API_KEY=your_key_here
```

Never commit `.env` or share your API key. Without a key, DocMind still extracts, indexes, and retrieves passages, and the API returns those passages in retrieval-only mode.

### 5. Start the API

```bash
uvicorn app.main:app --reload
```

- API docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## API usage

### Upload a PDF

```bash
curl -X POST "http://127.0.0.1:8000/documents/upload" \
  -F "file=@your-document.pdf"
```

### List indexed documents

```bash
curl "http://127.0.0.1:8000/documents"
```

### Ask a question

```bash
curl -X POST "http://127.0.0.1:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"question":"What are the main findings?","top_k":5}'
```

The response includes an answer, a mode (`generated`, `retrieval_only`, or `no_match`), and source passages with page numbers and similarity scores.

## MCP server

The MCP server exposes two tools:

- `list_indexed_documents`: list indexed PDF filenames
- `search_documents`: retrieve relevant passages for a question

Run it from the repository root:

```bash
python -m mcp_server.server
```

Configure your MCP-compatible client to launch that command in the project directory, using the same Python environment. The server and API share the same local data directory and embedding model configuration.

## Tests

```bash
pytest
```

The API and chunking tests do not need an OpenAI key or a downloaded embedding model.

## Project structure

```text
DocMind/
├── app/
│   ├── core/config.py
│   ├── services/
│   │   ├── answering.py
│   │   ├── chunking.py
│   │   └── knowledge_base.py
│   ├── main.py
│   └── schemas.py
├── mcp_server/
│   └── server.py
├── tests/
│   ├── test_api.py
│   ├── test_chunking.py
│   └── test_health.py
├── .env.example
├── .gitignore
└── requirements.txt
```

## Current limitations

- Text extraction is intended for text-based PDFs; scanned PDFs need an OCR step.
- The local FAISS index is designed for a single local application instance, not concurrent multi-user hosting.
- Re-uploading a document adds another set of chunks; document deletion and deduplication are not implemented yet.
- Generated answers require an OpenAI API key and incur provider usage costs.
- Retrieval quality has not yet been benchmarked against a labelled evaluation dataset.

## Roadmap

- OCR support for scanned PDFs
- Document deletion and duplicate detection
- Multi-user document isolation
- Retrieval evaluation and quality metrics
- A simple web interface
- Deployment and operational monitoring

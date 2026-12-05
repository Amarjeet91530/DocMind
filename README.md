# DocMind

DocMind is a document research assistant built around retrieval-augmented generation (RAG). The goal is to let a user add PDF documents, retrieve relevant passages, and ask questions grounded in those passages.

This repository starts with a small, testable API foundation. The document ingestion, vector retrieval, answer-generation, and MCP integration layers are planned as separate components so they can be implemented and verified independently.

## Current status

- [x] FastAPI application entry point and health endpoint
- [x] Basic project configuration and environment-variable example
- [x] Test scaffold for the API
- [ ] PDF text extraction and validation
- [ ] Text chunking and metadata
- [ ] Embedding generation and vector indexing
- [ ] Retrieval with source-page references
- [ ] Answer generation with grounded context
- [ ] MCP server exposing document-search tools

Features marked as incomplete are not implemented yet.

## Stack

- Python 3.11+
- FastAPI and Uvicorn
- Pydantic Settings
- Pytest

The retrieval and model provider choices will be added when those layers are implemented.

## Quick start

### 1. Create and activate a virtual environment

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

No API key is required for the current health-check endpoint.

### 4. Run the API

```bash
uvicorn app.main:app --reload
```

Open the interactive API docs at http://127.0.0.1:8000/docs and the health endpoint at http://127.0.0.1:8000/health.

### 5. Run tests

```bash
pytest
```

## Project layout

```text
DocMind/
├── app/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py
│   └── main.py
├── tests/
│   └── test_health.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Design direction

The intended request flow is:

1. Accept a PDF and validate its type and size.
2. Extract text while retaining page numbers.
3. Split text into overlapping chunks with document metadata.
4. Embed and index the chunks.
5. Retrieve the most relevant chunks for a question.
6. Generate an answer using only the retrieved context, and return source references.
7. Expose selected retrieval operations through an MCP server.

The implementation should make it clear when the documents do not contain enough information to answer a question.

## Configuration

See [`.env.example`](.env.example) for the settings supported by the current scaffold. Do not commit real API keys or private documents.

## Development

Keep ingestion, retrieval, and generation logic in separate modules. Add tests for each layer before connecting them to the API. Avoid reporting evaluation scores or capabilities until they have been measured against a documented test set.

## License

No license has been selected yet.

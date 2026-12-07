# NepDocs

NepDocs is an experimental multilingual assistant for researching Nepali tax,
payroll, VAT, labour, and related regulations. It is being built as a portfolio
project to explore PDF processing, Nepali OCR, hybrid retrieval, citations, and
full-stack AI application development.

The goal is to answer questions in English, Nepali, or a mixture of both, using
retrieved passages from source documents. Answers should include source
references and decline to make claims when the available evidence is
insufficient. NepDocs is not a substitute for professional legal or tax advice.

## Project overview

The planned system combines:

- **Document processing:** PyMuPDF, pdfplumber, and page-level Tesseract OCR
- **Backend:** Python 3.12+, FastAPI, Pydantic, SQLAlchemy, and PostgreSQL
- **Retrieval:** BAAI/bge-m3 embeddings, Qdrant, BM25, and Reciprocal Rank
  Fusion
- **Generation:** Provider-independent hosted/local LLM interface with
  citation validation
- **Frontend:** Next.js and TypeScript
- **Development:** Pytest, Ruff, and Docker Compose

For detailed architecture, requirements, phase-by-phase acceptance criteria,
and future work, see [Architecture and Planning](docs/architecture-and-planning.md).

## Current status

Initial implementations exist across the ten planned phases, but several
production capabilities remain incomplete:

- PDF extraction, normalization, chunking, and inventory tools are implemented.
- BGE-M3 was smoke-tested with Nepali and English text.
- Dense retrieval, BM25, RRF, document registry models, and citation checks
  have initial implementations.
- FastAPI endpoints and a Next.js interface build successfully.
- Chat is not yet wired to live retrieval and therefore currently returns an
  insufficient-evidence response.
- The evaluation dataset is empty; no retrieval quality metrics have been
  measured.
- Docker is not installed in the current environment, and live PostgreSQL /
  Qdrant integration remains to be verified.
- Tesseract Nepali (`nep`) language data is not installed locally.

## Development setup

Requirements: Python 3.12+, Node.js 22+, and (for the full service stack)
Docker Desktop.

### Backend checks

```powershell
cd C:\Users\avina\nepdocs
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\ruff.exe check backend/app backend/migrations tests scripts
```

### Frontend

```powershell
cd C:\Users\avina\nepdocs\frontend
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:3000`.

### Docker Compose

After installing Docker Desktop and preparing local environment values:

```powershell
cd C:\Users\avina\nepdocs
Copy-Item .env.example .env
docker compose up --build
```

The API and Swagger UI are available at `http://localhost:8000` and
`http://localhost:8000/docs`.

See [local setup notes](docs/setup.md) for additional information. Do not
commit `.env` credentials or private source documents.

## Verification snapshot

- Backend: **27 tests passed**
- Ruff: **all checks passed**
- Frontend: **Next.js production build passed**
- BGE-M3: **1024-dimensional Nepali/English embedding smoke test passed**
- Evaluation: **not benchmarked**
- Docker Compose: **syntax checked only; Docker unavailable in the environment**

## License

This project is distributed under the [MIT License](LICENSE).

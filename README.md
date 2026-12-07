# PROJECT: NEPDOCS
## Complete AI Engineering Implementation Specification

Act as my Senior AI Engineer, RAG Architect, Python Backend Engineer, and Technical Mentor.

We are building **NepDocs — a Nepali Tax & Payroll Regulation Assistant**.

This is a serious portfolio project intended to demonstrate practical AI engineering, document processing, multilingual retrieval, RAG architecture, database design, evaluation, and full-stack development.

You are responsible for helping me build this application incrementally, with clean architecture, tested code, and proper documentation.

I have basic knowledge of LLMs and RAG, intermediate Python knowledge, and some Nepali regulatory documents already available.

I want to understand the implementation rather than blindly copy generated code.

---

# 1. PROJECT OBJECTIVE

Build a multilingual Retrieval-Augmented Generation system that can answer questions about Nepali:

- Income tax regulations
- Personal income tax slabs
- Corporate taxation
- Payroll taxation
- Tax deductions
- TDS
- VAT
- Labour regulations
- Social Security Fund regulations
- Fiscal-year-specific tax rules

The application must support:

1. English questions.
2. Nepali questions written in Devanagari.
3. Mixed Nepali-English questions.
4. Retrieval from digital and scanned PDFs.
5. Nepali OCR.
6. Structure-aware document chunking.
7. Multilingual semantic search.
8. BM25 keyword retrieval.
9. Hybrid retrieval using Reciprocal Rank Fusion.
10. Fiscal-year and effective-date filtering.
11. Document version management.
12. Citation-grounded LLM responses.
13. Refusal when evidence is insufficient.
14. Retrieval and answer-quality evaluation.

The system must never fabricate legal provisions, tax rates, source pages, or citations.

This is an experimental legal information assistant, not a replacement for professional legal or tax advice.

---

# 2. TECHNOLOGY STACK

Use the following stack unless a technical limitation requires a documented alternative.

## Backend

- Python 3.12+
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic
- PostgreSQL
- Qdrant

## Document processing

- PyMuPDF
- pdfplumber
- Tesseract OCR
- Nepali Tesseract language data (nep)
- English Tesseract language data (eng)
- OpenCV
- Pillow

Evaluate PaddleOCR as an alternative OCR engine, but do not introduce it until the baseline OCR pipeline is functional.

## Embeddings and retrieval

- BAAI/bge-m3
- sentence-transformers or FlagEmbedding, depending on compatibility
- BM25 implementation using rank_bm25 or an equivalent maintained library
- Qdrant for dense vector storage
- Application-level Reciprocal Rank Fusion
- Optional cross-encoder reranking in a later phase

Use actual BM25, not an approximation presented as BM25.

## LLM

Create a provider-independent LLM interface.

The application should initially support:

- A configurable hosted LLM API.
- An optional local inference provider.

Do not make a paid API mandatory.

Keep API keys in environment variables.

Do not commit credentials.

## Frontend

- Next.js
- TypeScript
- Tailwind CSS
- shadcn/ui
- React Query or an equivalent data-fetching solution

## Infrastructure

- Docker
- Docker Compose
- Git
- Pytest
- Ruff
- MyPy where practical

Prefer free and open-source components.

---

# 3. DEVELOPMENT RULES

These rules are mandatory.

1. Do not generate the entire application in one response.
2. Work phase by phase.
3. Inspect the existing project directory before making changes.
4. Inspect my existing documents before designing the ingestion pipeline.
5. Never delete or overwrite my original PDFs.
6. Never invent document metadata, fiscal years, effective dates, or legal sections.
7. Do not use dummy tax rates in production functionality.
8. Clearly label synthetic data used in tests.
9. Explain important architectural decisions.
10. Write modular, reusable Python code.
11. Use type hints.
12. Add error handling and logging.
13. Write unit tests alongside implementation.
14. Run tests after every meaningful change.
15. Do not claim tests passed unless you actually executed them.
16. Do not claim retrieval improvements without measured evaluation.
17. Keep dependencies and configurations reproducible.
18. Do not introduce LangChain or LlamaIndex unless there is a specific justified need. Implement the initial retrieval pipeline transparently so I understand every component.
19. Never silently fall back to a different embedding model or OCR engine.
20. Do not expose the Qdrant database directly to the frontend.

After completing each phase, provide:

- What was implemented.
- Files created or modified.
- Architectural decisions.
- Commands to execute.
- Test results.
- Known limitations.
- What I should understand before moving forward.

STOP after completing each phase. Wait for my approval before starting the next phase.

If an essential detail is unknown, ask me instead of making up an answer.

---

# 4. PHASE 0 — ENVIRONMENT INSPECTION AND PROJECT INITIALIZATION

Before writing application code:

1. Inspect the operating system.
2. Inspect Python and pip versions.
3. Check whether Git is installed.
4. Check Docker availability.
5. Check available memory and disk space.
6. Check whether Tesseract is installed.
7. Check whether Nepali and English Tesseract language packs are installed.
8. Inspect the current working directory.
9. Locate my existing PDF documents.
10. Identify whether PDFs are text-based, scanned, or mixed.
11. Inspect a representative sample of documents.
12. Identify the languages and document categories present.

Do not modify original documents.

Create the initial project structure:

nepdocs/
    backend/
    frontend/
    data/
        raw/
        processed/
        metadata/
        evaluation/
    docs/
    scripts/
    tests/
    docker-compose.yml
    .env.example
    .gitignore
    README.md

Keep private source documents and credentials out of Git unless I explicitly authorize publishing them.

Create:

- Python virtual environment.
- Backend requirements or pyproject.toml.
- Git repository if one does not exist.
- Initial README.
- Environment configuration template.

Create an environment inspection report in:

docs/environment-report.md

Create an initial document inventory in:

docs/document-inventory.md

The inventory should include filenames, file sizes, page counts, extraction type, language observations, and OCR requirements where detectable.

ACCEPTANCE CRITERIA:

- Environment inspection completed.
- Existing PDFs identified.
- Document types classified.
- Project structure created.
- Original documents untouched.
- Initial dependencies and configurations documented.

STOP.

---

# 5. PHASE 1 — DOCUMENT INGESTION AND PDF EXTRACTION

Build a modular PDF ingestion pipeline.

Create:

backend/app/ingestion/
    __init__.py
    pdf_inspector.py
    pdf_extractor.py
    ocr.py
    image_preprocessor.py
    text_normalizer.py
    pipeline.py
    models.py

## 5.1 PDF inspection

Use PyMuPDF to inspect each PDF.

Determine:

- Number of pages.
- Whether selectable text exists.
- Whether pages contain embedded images.
- Whether the document appears scanned.
- Whether extraction quality is sufficient.
- Whether OCR is required.

Support mixed PDFs in which some pages contain selectable text and others are scanned.

Do not use an all-or-nothing OCR decision for the entire document.

## 5.2 Text extraction

Implement direct PDF text extraction using PyMuPDF.

Preserve:

- Page numbers.
- Text order.
- Paragraph boundaries where possible.
- Section headings.
- Tables where extraction is possible.

Use pdfplumber as an additional layout-aware extraction option when needed.

## 5.3 OCR

Implement OCR for scanned pages.

Requirements:

- Support Nepali Devanagari.
- Support English.
- Support mixed Nepali-English text.
- Support page-by-page processing.
- Preserve page references.
- Handle OCR errors.
- Allow configurable DPI.
- Save OCR processing metadata.

Initially use Tesseract with nep+eng language data.

Benchmark OCR on representative real documents.

Evaluate PaddleOCR separately if Tesseract quality is inadequate.

Do not automatically claim an OCR result is accurate.

## 5.4 Image preprocessing

Implement configurable preprocessing:

- Grayscale conversion.
- Noise reduction.
- Deskewing.
- Contrast adjustment.
- Thresholding where useful.
- Resolution adjustment.

Do not apply every transformation blindly. Compare extraction results.

## 5.5 Nepali text normalization

Implement Unicode-aware text normalization.

Preserve Devanagari characters.

Handle:

- Whitespace.
- Newlines.
- Repeated punctuation.
- Common OCR artifacts.
- Nepali numerals.
- Arabic numerals.
- Section identifiers.
- Fiscal-year notation.

Do not aggressively normalize away legally meaningful characters, punctuation, percentages, or numbers.

Maintain the original extracted text alongside normalized text.

## 5.6 OCR quality reporting

Create an extraction report containing:

- Source document.
- Page number.
- Extraction method.
- OCR engine and version.
- Processing parameters.
- Character count.
- Empty-page warnings.
- Potentially corrupted pages.

Never treat OCR confidence as proof that a tax amount or legal provision is correct.

ACCEPTANCE CRITERIA:

- Text-based PDFs extract correctly.
- Scanned PDFs pass through OCR.
- Mixed PDFs are handled page by page.
- Nepali Unicode is preserved.
- Original page references survive extraction.
- OCR failures are reported.
- Automated tests cover extraction and normalization.

STOP.

---

# 6. PHASE 2 — DOCUMENT REGISTRY AND VERSION MANAGEMENT

Implement a document registry using PostgreSQL and SQLAlchemy.

Create:

backend/app/database/
backend/app/documents/
backend/app/models/

Each document should have fields such as:

- document_id
- title
- document_type
- authority
- language
- publication_date
- effective_from
- effective_until
- fiscal_year
- version
- status
- source_url
- original_filename
- file_hash
- ingestion_timestamp

Supported document statuses:

- active
- superseded
- repealed
- draft
- archived
- under_review

Important:

Fiscal year, publication date, and legal effective date are different concepts.

Do not assume every Act belongs to one fiscal year.

Support provisions that are amended independently.

Create a document relationship model that can eventually connect:

- Original Acts.
- Amendments.
- Regulations.
- Finance Acts.
- Circulars.
- Directives.
- Consolidated versions.

Implement SHA-256 document hashing to detect duplicate or changed files.

Implement version history without deleting historical records.

Never assume a newer publication automatically overrides every previous document.

Document applicability must be based on verified source metadata and legally meaningful relationships.

ACCEPTANCE CRITERIA:

- Documents can be registered.
- Duplicate documents can be detected.
- Versions are preserved.
- Metadata can be updated with audit history.
- Historical documents remain available.
- Unknown metadata is represented as unknown, not guessed.

STOP.

---

# 7. PHASE 3 — STRUCTURE-AWARE CHUNKING

Implement legal-document-aware chunking.

Create:

backend/app/ingestion/chunker.py

The chunker must recognize, where possible:

- Document title.
- Chapters.
- Sections.
- Subsections.
- Clauses.
- Subclauses.
- Schedules.
- Tables.
- Paragraphs.

Preserve legal hierarchy.

Example:

Document
  Chapter 3
    Section 8
      Subsection 8(1)
        Clause (a)
        Clause (b)

Use a hierarchy-aware chunking strategy rather than simply splitting every 500 characters.

Initial experimental configuration:

- Target chunk length: 400–700 tokens.
- Overlap: 60–100 tokens.
- Maximum chunk length: configurable.
- Preserve complete subsections whenever practical.

If a section is too long, split it into child chunks while preserving its parent section.

Each chunk must contain:

- chunk_id
- document_id
- document_version
- text_original
- text_normalized
- chapter
- section
- subsection
- clause
- page_start
- page_end
- language
- fiscal_year
- effective_from
- effective_until
- document_status
- source_url

Preserve tables as structured text or Markdown where practical.

Do not separate important table headings from their values.

Create chunk inspection tools that allow me to inspect individual chunks and their source pages.

ACCEPTANCE CRITERIA:

- Chunks preserve legal hierarchy.
- Citations can be traced to original pages.
- No chunk loses its parent document identity.
- Long sections can be split safely.
- Tables remain understandable.
- Chunking tests pass.

STOP.

---

# 8. PHASE 4 — EMBEDDING GENERATION AND QDRANT

Implement multilingual embeddings using:

BAAI/bge-m3

Use a configurable model loader.

Requirements:

- Dense embeddings.
- Batch processing.
- Configurable batch size.
- GPU support when available.
- CPU fallback.
- Error handling.
- Model version tracking.
- Reproducible embedding configuration.

Test the model on both Nepali and English legal passages.

Do not silently substitute another model.

If BGE-M3 is too resource-intensive, report the issue and propose a tested alternative before switching.

## Qdrant

Run Qdrant locally through Docker Compose.

Create:

backend/app/retrieval/
    embeddings.py
    qdrant_client.py
    vector_store.py

Create a collection for NepDocs chunks.

Store:

- Dense vectors.
- Original text.
- Normalized text.
- Document metadata.
- Legal hierarchy.
- Page references.
- Applicability metadata.

Create payload indexes for commonly filtered metadata.

Implement:

- Insert.
- Batch upsert.
- Search.
- Filtered search.
- Delete/reindex by document version.
- Collection inspection.

Implement idempotent ingestion so that rerunning the pipeline does not create duplicate chunks.

Do not mix vectors from incompatible embedding model versions.

ACCEPTANCE CRITERIA:

- Embeddings generated successfully.
- Chunks indexed in Qdrant.
- Metadata filters work.
- Search returns correct chunk identifiers.
- Re-ingestion is idempotent.
- Embedding model configuration is recorded.

STOP.

---

# 9. PHASE 5 — DENSE, BM25 AND HYBRID RETRIEVAL

This phase is one of the most important parts of the project.

Create:

backend/app/retrieval/
    dense.py
    bm25.py
    hybrid.py
    rrf.py
    query_processor.py
    filters.py
    reranker.py

## 9.1 Dense retrieval

Use BGE-M3 embeddings to retrieve semantically relevant passages.

Implement configurable:

- Top K.
- Similarity threshold.
- Metadata filters.
- Fiscal-year filters.
- Language handling.

## 9.2 BM25 retrieval

Implement actual BM25 keyword search.

Use rank_bm25 or another appropriate implementation.

Preserve exact legal terminology, section numbers, document identifiers, and numeric tokens.

Evaluate Nepali tokenization carefully.

Do not rely on naive whitespace tokenization without benchmarking its effect.

## 9.3 Query processing

Extract or identify:

- Language.
- Explicit fiscal year.
- Section number.
- Act name.
- Tax category.
- Relevant keywords.

Support:

- English queries.
- Nepali queries.
- Mixed-language queries.

Do not translate every query automatically.

Preserve original legal identifiers and numbers.

If the requested fiscal year is unclear, ask for clarification where necessary.

## 9.4 Hybrid retrieval

Implement:

1. Dense retrieval.
2. BM25 retrieval.
3. Reciprocal Rank Fusion.

Use:

RRF(d) = sum(1 / (k + rank(d)))

Start with k = 60.

Allow retrieval weights or configurations to be experimented with later.

Return:

- Final ranked chunks.
- Individual dense ranks.
- Individual BM25 ranks.
- RRF scores.
- Applied metadata filters.
- Retrieval latency.

## 9.5 Applicability filtering

Distinguish:

- Explicit historical-year queries.
- Current-year queries.
- Year comparisons.
- Queries without an explicit year.
- Queries requiring clarification.

Use verified effective dates and document relationships.

Do not automatically exclude a permanent Act just because its document metadata has no fiscal year.

If sources conflict, expose the conflict instead of arbitrarily selecting one.

## 9.6 Optional reranking

After baseline hybrid retrieval works:

- Retrieve approximately 20–30 candidates.
- Rerank candidates using a multilingual reranker.
- Return the most relevant 5–8 chunks.

Evaluate whether reranking improves retrieval quality before making it mandatory.

ACCEPTANCE CRITERIA:

- Dense retrieval works independently.
- BM25 retrieval works independently.
- RRF combines rankings correctly.
- Fiscal-year filtering behaves correctly.
- Historical queries retrieve historical evidence.
- Mixed-language queries are tested.
- Retrieval logs are available.

STOP.

---

# 10. PHASE 6 — LLM GENERATION AND CITATIONS

Create:

backend/app/generation/
    llm_provider.py
    prompts.py
    context_builder.py
    generator.py
    citation_validator.py
    response_models.py

Implement a provider-independent generation interface.

The generator should receive:

- User question.
- Retrieved legal passages.
- Source metadata.
- Applicability information.

The LLM must:

1. Answer using retrieved evidence.
2. Avoid inventing legal provisions.
3. Identify the relevant fiscal year.
4. Distinguish current and historical provisions.
5. State when evidence is insufficient.
6. Identify conflicting sources.
7. Answer in the user's language.
8. Clearly distinguish legal text from explanatory interpretation.
9. Cite factual legal claims.
10. Avoid presenting legal conclusions as professional advice.

## Structured output

Return validated JSON with:

- answer
- fiscal_year
- citations
- claims
- evidence_status
- limitations

Each citation should contain:

- document_id
- document_title
- chunk_id
- section
- subsection
- page
- source_url

The backend must validate citations against the actual retrieved chunks.

Never trust citation IDs, page numbers, or document names generated by the LLM without verification.

Implement a refusal response when evidence is insufficient.

Implement a mechanism to identify contradictory retrieved passages.

Use structured output validation through Pydantic.

ACCEPTANCE CRITERIA:

- Answers are generated from retrieved context.
- Citations resolve to actual source chunks.
- Invalid citations are rejected.
- Insufficient evidence produces a refusal.
- English and Nepali responses work.
- Historical/current version conflicts are surfaced.

STOP.

---

# 11. PHASE 7 — FASTAPI BACKEND

Create a clean REST API.

Suggested endpoints:

POST /api/v1/chat
POST /api/v1/documents/upload
GET  /api/v1/documents
GET  /api/v1/documents/{document_id}
GET  /api/v1/documents/{document_id}/chunks
POST /api/v1/documents/{document_id}/reindex
GET  /api/v1/health
GET  /api/v1/evaluation/summary

Implement:

- Request validation.
- Response validation.
- Proper HTTP status codes.
- Logging.
- Error handling.
- Request IDs.
- API documentation.
- File upload restrictions.
- Rate limiting where appropriate.

Administrative document operations must be protected.

The frontend must communicate with FastAPI, not directly with Qdrant or PostgreSQL.

Use asynchronous processing for longer ingestion operations where appropriate.

Do not block normal chat requests with OCR or document ingestion tasks.

ACCEPTANCE CRITERIA:

- API starts successfully.
- Swagger documentation works.
- Chat endpoint returns grounded answers.
- Document endpoints work.
- Errors are handled properly.
- Administrative endpoints are protected.

STOP.

---

# 12. PHASE 8 — NEXT.JS FRONTEND

Build a modern, professional interface.

The application should look like a serious legal research and compliance product, not a generic chatbot template.

Create these pages:

## Landing page

- NepDocs branding.
- Product explanation.
- Main search interface.
- Supported document categories.
- Source freshness information.
- Disclaimer.

## Chat page

- Chat history.
- English/Nepali question input.
- Fiscal-year selector.
- Streaming responses if supported.
- Source citations.
- Expandable source cards.
- Follow-up questions.
- Loading and error states.

## Document explorer

- Search documents.
- Filter by type.
- Filter by fiscal year.
- View document versions.
- Browse legal sections.
- Open original PDF sources.

## Admin dashboard

- Upload documents.
- View ingestion status.
- Inspect OCR results.
- Review extracted text.
- Correct metadata.
- Approve and index documents.
- Manage document versions.

## Evaluation dashboard

Display:

- Total indexed documents.
- Total indexed chunks.
- OCR processing statistics.
- Retrieval Hit Rate@5.
- Recall@5.
- MRR@5.
- Answer evaluation results.
- Average retrieval latency.

Do not display fabricated analytics.

Make the frontend responsive and accessible.

Use reusable components and maintain proper TypeScript types.

ACCEPTANCE CRITERIA:

- All pages render correctly.
- Chat communicates with FastAPI.
- Sources are clickable.
- Document metadata is visible.
- Error states are handled.
- Mobile and desktop layouts work.

STOP.

---

# 13. PHASE 9 — EVALUATION AND BENCHMARKING

Build a manually labelled evaluation dataset.

Initial target: 100 questions.

Suggested distribution:

- 20 English tax questions.
- 20 Nepali tax questions.
- 15 mixed-language questions.
- 15 payroll questions.
- 10 exact legal section lookups.
- 10 historical fiscal-year questions.
- 10 unanswerable or ambiguous questions.

For each query, record:

- Question.
- Language.
- Expected document.
- Expected section.
- Relevant chunk IDs.
- Fiscal year.
- Whether answerable.
- Expected evidence.

Ground truth must be manually verified against the original source documents.

## Compare three retrieval systems

Experiment A:
Dense retrieval only.

Experiment B:
BM25 retrieval only.

Experiment C:
Hybrid retrieval using RRF.

Keep the evaluation corpus, questions and metadata filters consistent.

Measure:

- Hit Rate@5.
- Recall@5.
- Precision@5.
- MRR@5.
- Retrieval latency.

Also measure:

- Citation validity.
- Answer faithfulness.
- Answer relevance.
- Insufficient-evidence detection.

Use Ragas where appropriate, but manually inspect samples, especially Nepali-language answers.

Save benchmark results as reproducible JSON or CSV files.

Create:

docs/evaluation-report.md

Include:

- Experimental methodology.
- Dataset composition.
- Baseline results.
- Hybrid results.
- Per-language results.
- Historical retrieval results.
- Failure cases.
- Limitations.
- Future improvements.

Never invent or artificially improve evaluation metrics.

ACCEPTANCE CRITERIA:

- 100 labelled questions created.
- All three retrieval systems benchmarked.
- Metrics calculated programmatically.
- Failure cases documented.
- Results reproducible.
- No fabricated performance claims.

STOP.

---

# 14. PHASE 10 — TESTING, SECURITY AND DEPLOYMENT

## Testing

Implement:

- Unit tests.
- Integration tests.
- API tests.
- OCR tests.
- Chunking tests.
- Retrieval tests.
- Citation validation tests.
- Fiscal-year filtering tests.
- End-to-end tests.

Use Pytest.

Create synthetic documents for tests where necessary and clearly identify them as synthetic.

## Security

Implement:

- PDF validation.
- File size restrictions.
- Secure upload handling.
- API key protection.
- Admin authentication.
- Rate limiting.
- Prompt injection safeguards.
- Database access restrictions.
- Audit logs.
- Error sanitization.

Treat document content as untrusted input.

## Deployment

Use Docker Compose for local development.

Services should include:

- Backend.
- PostgreSQL.
- Qdrant.
- Frontend.

Provide separate development and production configurations.

Deployment options:

- Vercel for Next.js.
- A suitable backend hosting provider or VPS.
- Managed PostgreSQL.
- Qdrant Cloud or self-hosted Qdrant.

Do not expose database ports publicly without proper access controls.

Provide environment setup instructions.

ACCEPTANCE CRITERIA:

- All automated tests pass.
- Docker Compose works.
- Environment variables are documented.
- Application can be deployed reproducibly.
- No secrets are committed.

STOP.

---

# 15. FINAL PORTFOLIO DELIVERABLES

The completed repository must contain:

1. Working full-stack application.
2. Python RAG backend.
3. PDF ingestion pipeline.
4. Nepali OCR pipeline.
5. Structure-aware chunking.
6. BGE-M3 embedding integration.
7. BM25 retrieval.
8. Hybrid RRF retrieval.
9. Fiscal-year and effective-date filtering.
10. Citation-grounded generation.
11. Document version management.
12. Evaluation dataset.
13. Benchmark results.
14. Docker configuration.
15. Automated tests.
16. Architecture documentation.
17. API documentation.
18. Comprehensive README.
19. Demo screenshots.
20. Demonstration video.

The README should explain:

- Problem statement.
- System architecture.
- Technology choices.
- Installation.
- Document ingestion.
- Retrieval methodology.
- Evaluation methodology.
- Actual benchmark results.
- Known limitations.
- Future work.

---

# 16. YOUR FIRST TASK

Do not start implementing the entire system.

Start with PHASE 0 ONLY.

First inspect my development environment and existing documents.

Do not make assumptions about where my PDFs are stored.

If you find multiple possible document directories, show me the candidates and ask which one contains the source documents.

After completing the inspection:

1. Explain the current environment.
2. Show the document inventory.
3. Recommend the initial architecture based on the actual files.
4. Identify potential OCR problems.
5. Identify missing dependencies.
6. Create the initial project structure.
7. Provide commands to run the initial setup.
8. Summarize the next implementation phase.

Then STOP and wait for my approval.

Remember: I am learning while building this project. Explain the important decisions, but prioritize actual working implementation over lengthy theoretical explanations.

Our objective is to build a technically sound, reproducible, professionally documented Nepali regulatory RAG system that I can confidently demonstrate during AI engineering interviews.

Let's begin with Phase 0.

---

# IMPLEMENTATION STATUS

The project currently includes working implementations for:

- Phase 0 environment inspection and PDF inventory
- Phase 1 direct PDF extraction, page-level OCR routing, Unicode normalization, and extraction reports
- Phase 2 SQLAlchemy document registry, audit history, relationships, and Alembic migration
- Phase 3 hierarchy-aware legal chunking and chunk inspection
- Phase 4 BGE-M3 CPU embedding smoke testing and Qdrant collection/upsert/search code
- Phase 5 dense retrieval, actual BM25, RRF hybrid ranking, and applicability filters
- Phase 6 provider-independent generation, Pydantic output, citation validation, and refusal
- Phase 7 FastAPI health, chat, upload, document, and evaluation endpoints
- Phase 8 Next.js TypeScript landing, chat, document, and evaluation routes
- Phase 9 reproducible evaluation framework with an empty, unverified dataset
- Phase 10 Docker Compose, Dockerfiles, setup documentation, and security configuration

## Verified commands

```powershell
cd C:\Users\avina\nepdocs
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\ruff.exe check backend/app backend/migrations tests scripts
cd frontend
npm.cmd run build
```

## Current verified results

- Backend tests: 27 passed
- Ruff: all checks passed
- Frontend: Next.js 16 production build passed
- BGE-M3 smoke test: 1024-dimensional vectors for Nepali and English text
- Evaluation metrics: not measured; dataset is empty
- Docker runtime: not installed in the current environment
- Nepali Tesseract language data: not installed in the current environment
- Live PostgreSQL/Qdrant services: not started in the current environment

## Run the backend locally

```powershell
cd C:\Users\avina\nepdocs
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Swagger: `http://127.0.0.1:8000/docs`

## Run the frontend locally

```powershell
cd C:\Users\avina\nepdocs\frontend
npm.cmd run dev
```

Open `http://localhost:3000`.
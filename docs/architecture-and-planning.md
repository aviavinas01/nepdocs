# NepDocs Architecture and Project Plan

## 1. Project vision

NepDocs is an experimental multilingual Retrieval-Augmented Generation (RAG)
assistant for Nepali tax, payroll, labour, and related regulations. It is intended
to demonstrate practical AI engineering, document processing, multilingual
retrieval, database design, evaluation, and full-stack development.

The assistant should answer questions about:

- Income tax and personal income tax slabs
- Corporate taxation and payroll taxation
- Tax deductions and tax deducted at source (TDS)
- Value-added tax (VAT)
- Labour and Social Security Fund (SSF) regulations
- Fiscal-year-specific rules and historical provisions

It must support English, Nepali in Devanagari, and mixed-language questions;
digital, scanned, and mixed PDFs; citations grounded in verified sources; and
refusal when the available evidence is insufficient.

NepDocs is an information assistant, not a substitute for professional legal or
tax advice. It must never fabricate legal provisions, tax rates, source pages,
document metadata, or citations.

## 2. Architecture overview

```text
PDF sources
    |
    v
Inspection -> direct extraction / page-level OCR -> normalization
    |
    v
Document registry (PostgreSQL) -> hierarchy-aware chunks
    |                                  |
    |                                  +--> BM25 index
    |                                  |
    +--> document/version metadata     +--> BGE-M3 embeddings -> Qdrant
                                                  |
                                                  v
                                      Dense + BM25 retrieval
                                                  |
                                                  v
                                          RRF / filters
                                                  |
                                                  v
                                     grounded LLM generation
                                                  |
                                                  v
                                    citation validation/API
                                                  |
                                                  v
                                           Next.js UI
```

### Backend services

- **FastAPI** exposes chat, document, health, and evaluation endpoints.
- **PostgreSQL** stores document identity, verified metadata, version
  relationships, statuses, and metadata audit history.
- **Qdrant** stores chunk vectors and payloads for dense retrieval.
- **BM25** provides exact-term retrieval for Nepali legal terminology,
  document identifiers, section numbers, and numeric tokens.
- **Application-level RRF** combines dense and BM25 ranked lists.
- **LLM provider interface** permits hosted or local inference without making a
  paid provider mandatory.

### Document processing

PyMuPDF is the primary PDF inspector and text extractor. pdfplumber can be used
when layout-aware extraction is needed. Tesseract with `nep+eng` is the baseline
OCR engine. OCR is selected page by page so mixed documents do not force
unnecessary OCR on text pages. OpenCV and Pillow support optional, configurable
image preprocessing.

Keep original extracted text alongside normalized text. Preserve page numbers,
legal hierarchy, numerals, percentages, punctuation, and source references.
OCR confidence is not evidence that a legal amount or provision is correct.
PaddleOCR may be evaluated only after a working Tesseract baseline has been
measured.

### Retrieval and generation

- Embedding model: `BAAI/bge-m3`, version/configuration recorded.
- Dense vectors are normalized and stored in Qdrant.
- BM25 is an actual BM25 implementation, not a lexical approximation.
- Reciprocal Rank Fusion starts with `k = 60`.
- Fiscal-year and effective-date filtering relies on verified metadata and
  legal relationships, never filename assumptions.
- The LLM only receives retrieved evidence and must respond in the user's
  language, identify uncertainty/conflicts, and cite verifiable chunks.
- Citation identifiers and page numbers are checked against retrieved chunks.
- Empty or inadequate evidence produces a refusal instead of an invented answer.

### Frontend

Next.js and TypeScript provide the user interface. The frontend calls FastAPI
only; it must not connect directly to PostgreSQL or Qdrant. The planned product
includes a chat/search interface, document explorer, protected admin workflow,
and an evaluation dashboard that displays only measured data.

## 3. Technology choices

| Area | Planned technology |
|---|---|
| Runtime | Python 3.12+ |
| API and validation | FastAPI, Pydantic |
| Relational data | PostgreSQL, SQLAlchemy, Alembic |
| Vector database | Qdrant |
| PDF processing | PyMuPDF, pdfplumber |
| OCR | Tesseract `nep` + `eng`; evaluate alternatives later |
| Image processing | OpenCV, Pillow |
| Embeddings | BAAI/bge-m3 via sentence-transformers or compatible loader |
| Keyword retrieval | rank_bm25 or equivalent maintained BM25 implementation |
| Rank fusion | Application-level Reciprocal Rank Fusion |
| LLM | Provider-independent hosted/local interface |
| Frontend | Next.js, TypeScript, Tailwind CSS |
| Local infrastructure | Docker Compose |
| Quality | Pytest, Ruff; MyPy where practical |

Do not introduce LangChain or LlamaIndex without a specific documented need.
Do not silently substitute an embedding model or OCR engine. Keep credentials
in environment variables and out of source control.

## 4. Data and legal applicability principles

1. Never overwrite or delete original source PDFs during ingestion.
2. Keep unknown metadata unknown; do not infer fiscal years, effective dates,
   authorities, or legal sections.
3. Publication date, effective date, and fiscal year are distinct concepts.
4. An Act may be continuously applicable or amended provision by provision;
   do not force every Act into one fiscal year.
5. A new publication does not automatically override every earlier source.
6. Preserve historical versions and represent amendments through explicit,
   auditable relationships.
7. When sources conflict, expose the conflict rather than selecting one
   arbitrarily.
8. Treat source-document content as untrusted input.
9. Keep private documents and credentials out of Git unless publication is
   explicitly authorized.
10. Synthetic test data must be clearly labelled and must not be presented as
    real law or production evaluation.

## 5. Development workflow

- Build incrementally by phase; do not generate the whole system at once.
- Inspect the repository and source documents before changing their handling.
- Make modular, typed changes and explain consequential design decisions.
- Add focused tests with implementation and run them after meaningful changes.
- Keep dependencies and configuration reproducible.
- Do not claim test results, OCR quality, or retrieval improvement without
  executing the relevant checks.
- At each phase boundary, document implementation, changed files, decisions,
  commands, test results, limitations, and the next learning objective.
- Stop at phase boundaries for approval before moving to the next phase.

## 6. Phased roadmap

### Phase 0 — Environment inspection and project initialization

Inspect operating system, Python/pip, Git, Docker, memory/disk, Tesseract and
language packs, workspace structure, and source PDFs. Identify PDF page counts,
text/image characteristics, languages, and categories from representative
documents without modifying originals.

Initialize the project directories, Python environment, dependency manifest,
Git repository if needed, `.env.example`, `.gitignore`, environment report, and
document inventory.

**Acceptance:** environment report and document inventory are recorded; source
PDFs remain unchanged; project setup is reproducible.

### Phase 1 — Document ingestion and PDF extraction

Implement page-by-page PDF inspection, direct PyMuPDF extraction, optional
pdfplumber layout-aware extraction, Tesseract OCR, configurable preprocessing,
Unicode-aware Nepali normalization, and extraction reporting.

The report records source, page number, extraction method, OCR engine/version,
parameters, character count, empty-page warnings, and suspected corruption.
Keep original and normalized text separately.

**Acceptance:** text PDFs extract; scanned pages route through OCR; mixed PDFs
are handled page by page; Devanagari and legal identifiers survive; failures
and page references are reported and tested.

### Phase 2 — Document registry and version management

Create SQLAlchemy models and PostgreSQL migrations for document identity,
verified metadata, file hash, status, version, and ingestion timestamp. Support
active, superseded, repealed, draft, archived, and under-review statuses.
Represent relationships among Acts, amendments, regulations, Finance Acts,
circulars, directives, and consolidated documents. Record metadata changes in
an audit trail.

**Acceptance:** registration, SHA-256 duplicate detection, multiple versions,
relationships, auditable metadata changes, and historical retention work.
Unknown values remain unset.

### Phase 3 — Structure-aware chunking

Parse legal hierarchy where detectable: document title, chapter, section,
subsection, clause/subclause, schedule, table, and paragraph. Preserve
document/version identity, original and normalized text, hierarchy, page range,
language, fiscal year, effective dates, status, and source URL.

Use configurable initial experiments around 400–700 tokens with 60–100 token
overlap. Preserve complete subsections when practical; split oversized sections
into child chunks retaining their parent hierarchy. Preserve table headers with
values. Provide chunk inspection tools.

**Acceptance:** hierarchy and page citations are traceable; long sections split
safely; tables remain understandable; tests cover chunk boundaries.

### Phase 4 — Embeddings and Qdrant

Load BGE-M3 through a configurable model loader, with batching, GPU use when
available, CPU use otherwise, explicit errors, and recorded model/version
configuration. Test English and Nepali legal passages.

Create a Qdrant collection with dense vectors and complete chunk metadata.
Implement collection initialization, indexes for common metadata, batch
upsert, filtered search, inspection, and deletion/reindexing by document
version. Make ingestion idempotent and prevent incompatible embedding models
from sharing a collection.

**Acceptance:** vectors and metadata index/search correctly; re-ingestion does
not duplicate points; model configuration is recorded. Any alternative model
requires evidence and approval before substitution.

### Phase 5 — Dense, BM25, and hybrid retrieval

Implement independently testable dense and BM25 retrieval. Preserve exact legal
terms, Devanagari/Arabic numerals, section identifiers, and document IDs.
Benchmark tokenization instead of assuming whitespace splitting is sufficient.

Identify query language, explicit fiscal year, section number, Act name, tax
category, and keywords without automatically translating every query. Support
English, Nepali, mixed-language, historical, comparison, and ambiguous queries.
Ask for clarification when the fiscal year is essential but unclear.

Fuse rankings using `RRF(d) = sum(1 / (k + rank(d)))`, initially `k = 60`.
Return final rankings, component ranks, scores, applied filters, and latency.
Only add optional multilingual cross-encoder reranking after measuring whether
it improves the baseline.

Applicability filters must retain permanent Acts without fiscal-year metadata,
use verified effective dates and relationships, and expose conflicts.

**Acceptance:** dense, BM25, RRF, mixed-language queries, and historical/year
filters have focused tests and observable retrieval logs.

### Phase 6 — LLM generation and citations

Build a provider-independent interface for hosted and optional local inference.
Supply the question, retrieved passages, verified source metadata, and
applicability context. Require the model to answer in the user's language,
separate legal wording from explanation, identify fiscal year, surface
conflicts, cite factual claims, and refuse when evidence is inadequate.

Validate a Pydantic JSON response containing answer, fiscal year, citations,
claims, evidence status, and limitations. Validate every citation's chunk,
document, section, and page against the retrieved set; never trust model-created
source identifiers.

**Acceptance:** valid answers cite retrieved chunks; invalid citations are
rejected; insufficient evidence yields a refusal; Nepali and English responses
are validated.

### Phase 7 — FastAPI backend

Provide versioned endpoints for chat, PDF upload, document list/detail/chunks,
document reindexing, health, and evaluation summary. Add request/response
validation, appropriate status codes, logging/request IDs, safe error messages,
file limits, administrative authentication, and API documentation.

Use asynchronous background work for longer OCR/ingestion jobs. Chat must not
be blocked by ingestion. The frontend must never access databases directly.

**Acceptance:** service and Swagger start; chat is evidence-grounded; document
operations are protected and errors are explicit.

### Phase 8 — Next.js frontend

Create a professional, accessible, responsive legal research interface:

- Landing/search with supported categories, source freshness, and disclaimer
- English/Nepali chat with history, fiscal-year choice, loading/errors, and
  clickable source cards
- Document explorer with type/year filters, versions, legal sections, and
  original source links
- Protected admin tools for upload, OCR review, metadata correction, approval,
  indexing, and version management
- Evaluation dashboard for measured document/chunk/OCR/retrieval/answer
  statistics only

Use reusable components and explicit TypeScript API types. Do not display
fabricated analytics.

**Acceptance:** pages render on mobile/desktop, API communication is correct,
citations are clickable, and failure/loading states are usable.

### Phase 9 — Evaluation and benchmarking

Build a manually verified initial dataset of 100 questions:

- 20 English tax questions
- 20 Nepali tax questions
- 15 mixed-language questions
- 15 payroll questions
- 10 exact legal-section lookups
- 10 historical fiscal-year questions
- 10 unanswerable or ambiguous questions

Each entry records the question, language/category, expected document/section,
relevant chunk IDs, fiscal year, answerability, and expected evidence. Verify
ground truth against source PDFs.

Compare dense-only, BM25-only, and hybrid RRF over the same corpus and filters.
Measure Hit Rate@5, Recall@5, Precision@5, MRR@5, latency, citation validity,
faithfulness, relevance, and insufficient-evidence detection. Manually inspect
Nepali examples. Save reproducible JSON/CSV results and document methodology,
composition, per-language and historical results, failures, limitations, and
future work. Ragas may be evaluated where appropriate but does not replace
manual review.

**Acceptance:** target 100 questions are verified; all three retrieval systems
are measured consistently; failure cases and limitations are documented; no
metric is invented.

### Phase 10 — Testing, security, and deployment

Maintain unit, integration, API, OCR, chunking, retrieval, citation,
fiscal-year, and end-to-end tests. Use clearly marked synthetic documents in
tests where needed.

Security requirements include PDF validation, file-size limits, secure upload
paths, secret protection, administrator authentication, rate limiting where
appropriate, prompt-injection safeguards, restricted database access, audit
logs, and sanitized errors. Treat documents as untrusted input.

Use Docker Compose for local services: backend, PostgreSQL, Qdrant, and
frontend. Document separate development/production considerations, environment
variables, migrations, and deployment options such as Vercel, managed
PostgreSQL, Qdrant Cloud, or a protected VPS. Do not publish database ports
without access controls.

**Acceptance:** tests pass; Compose and environment setup are reproducible;
secrets are absent from source control; deployment limitations are explicit.

## 7. Final portfolio deliverables

1. Working full-stack application
2. Python RAG backend and PDF ingestion pipeline
3. Nepali OCR and structure-aware chunking
4. BGE-M3 embedding and Qdrant integration
5. BM25 and hybrid RRF retrieval
6. Fiscal-year/effective-date filtering
7. Citation-grounded generation and document versioning
8. Manually verified evaluation dataset and reproducible benchmark results
9. Docker configuration and automated tests
10. Architecture, API, setup, and evaluation documentation
11. README with problem, architecture, setup, retrieval, evaluation, measured
    results, limitations, and future work
12. Demo screenshots and demonstration video

## 8. Current implementation state

The repository has implemented initial versions of all ten phases, but
implementation does not mean every production acceptance criterion is complete.
Current verified state and blockers:

- PDF inventory: 11 files, 10 unique hashes; two files are duplicates.
- Most sources are text-based. Two PDFs have mixed/image-heavy pages requiring
  page-level OCR assessment.
- Phase 1–3 extraction, normalization, chunking, and inspection utilities exist.
- BGE-M3 CPU embedding smoke test returned 1024-dimensional vectors for Nepali
  and English.
- BM25, dense retrieval, and RRF components exist.
- Citation validation and insufficient-evidence behavior exist.
- FastAPI and Next.js applications build; live retrieval is not yet wired to
  chat.
- The evaluation framework exists, but its labelled dataset is empty and no
  retrieval benchmark has been measured.
- Docker Desktop is not available in the development environment; Compose has
  only been syntax-checked, not run.
- Tesseract is installed locally, but Nepali `nep` language data is missing.
- Live PostgreSQL/Qdrant service integration remains to be verified.

Do not describe the application as production-ready until these blockers and
the phase acceptance criteria are addressed and verified.

# Environment Report

## System

- Operating system: Microsoft Windows, NT 10.0.26100.0
- CPU: not yet recorded
- Memory: approximately 7.34 GB total
- Disk: C: approximately 19.16 GB free; D: approximately 51.86 GB free
- Git: 2.49.0
- Docker: not installed or not available on `PATH`

## Python

- Project-compatible Python 3.12.4 is installed.
- Python 3.11.9 is also available.
- Python 3.13.3 is also installed.
- The project virtual environment will use Python 3.12.

## PDF and OCR tools

- Tesseract OCR 5.4.0 is installed at `C:\Program Files\Tesseract-OCR\tesseract.exe`.
- Tesseract is not currently available on `PATH`.
- Only the `eng` and `osd` Tesseract language packs were found.
- Nepali `nep` language data is missing.
- PyMuPDF and pdfplumber are installed in the Python 3.12 project environment.
- PaddleOCR has not been evaluated.

## Project state

- `C:\Users\avina\nepdocs` was not a Git repository before Phase 0 initialization.
- The workspace contains a partial scaffold of empty backend modules and empty documentation/configuration files.
- 11 project PDFs are available in `C:\Users\avina\nepdocs\pdfs`.
- The PDFs were inspected with PyMuPDF and pdfplumber dependencies in the Python 3.12 environment.
- Ten PDFs are unique; `1714977234_32.pdf` and `Yojana_ThapaSOP.pdf` are byte-identical.
- Most PDFs are text-based; `2039181354_7iaznli.pdf` and `बार्षिक प्रगति प्रतिवेदन_p83ycyl.pdf` are mixed and may need page-level OCR.

## Missing setup actions

1. Install Docker Desktop or use an alternative local service setup.
2. Add Tesseract to `PATH` or configure an explicit executable path.
3. Install Tesseract Nepali language data.
4. Confirm or copy the actual regulatory source PDFs into `data/raw`.
5. Initialize the Git repository and Python virtual environment.


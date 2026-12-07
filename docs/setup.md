# Local setup

## Backend

```powershell
cd C:\Users\avina\nepdocs
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
pytest -q
ruff check backend/app backend/migrations tests scripts
```

## Docker deployment

Docker Desktop is not installed in the current environment. On a machine with Docker:

```powershell
cd C:\Users\avina\nepdocs
Copy-Item .env.example .env
docker compose up --build
```

Services:

- Frontend: http://localhost:3000
- Backend and Swagger: http://localhost:8000/docs
- PostgreSQL: 127.0.0.1:5432
- Qdrant: 127.0.0.1:6333

Never publish real `.env` credentials or source PDFs.

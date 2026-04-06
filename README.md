# CareMatch AI Demo

AI-powered caregiver matching system for the NYC elderly care sector. Uses a **Hybrid AI Architecture**: a deterministic weighted scoring engine computes matches, then a local LLM (Ollama) translates results into natural language explanations.

## Prerequisites

- **Python 3.9+**
- **Node.js 18+**
- **Ollama** — install from [ollama.com](https://ollama.com), then pull a model:
  ```bash
  ollama pull llama3.1:8b
  ```

## Quick Start

### 1. Backend (FastAPI)

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn api.main:app --reload
```

Runs on **http://localhost:8000**.

### 2. Frontend (Next.js)

```bash
cd frontend
npm install
npm run dev
```

Runs on **http://localhost:3000**.

### 3. Open the App

Visit **http://localhost:3000** — select a client, fill in the service request, and click **Generate AI Match**.

## Configuration

Copy and optionally edit the environment file:

```bash
cp .env.example .env
```

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_MODEL` | `llama3.1:8b` | Ollama model for explanations |

## Project Structure

```
backend/
  api/main.py              # FastAPI entry point
  api/routes.py            # API endpoints
  core/matching_engine.py  # Two-pass deterministic matching
  core/llm_service.py      # LLM orchestration (Ollama)
  data/                    # Static JSON (clients, caregivers)
  tests/                   # 49 tests
frontend/
  src/app/page.tsx         # Main dashboard
  src/components/          # UI components
  src/hooks/               # React hooks
```

## API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/v1/data/seed` | All clients + caregivers |
| POST | `/api/v1/match/generate` | Run matching + LLM explanations |
| POST | `/api/v1/match/query` | Follow-up questions about a match |
| POST | `/api/v1/admin/reset` | Reload data for demo reset |

## Running Tests

```bash
cd backend
python -m pytest
```

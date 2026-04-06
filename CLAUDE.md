# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

CareMatch AI Demo — a 3-week prototype of an AI-powered caregiver matching system for the NYC elderly care sector. Uses a **Hybrid AI Architecture**: a deterministic weighted scoring engine computes matches, then an LLM (Anthropic Claude or OpenAI) translates results into natural language explanations. No database — all data is static JSON loaded in-memory.

## Development Commands

### Backend (Python/FastAPI)
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn api.main:app --reload          # Run dev server
python scripts/generate_mock_data.py              # Regenerate synthetic data
python -m pytest                                  # Run all tests
python -m pytest tests/test_matching.py -k "test_name"  # Run single test
```

### Frontend (Next.js/React/Tailwind)
```bash
cd frontend
npm install
npm run dev         # Run dev server
npm run build       # Production build
npm run lint        # Lint
```

## Architecture

### Backend
- **`backend/api/main.py`** — FastAPI entry point
- **`backend/api/routes.py`** — Endpoint definitions
- **`backend/core/matching_engine.py`** — Two-pass deterministic matching algorithm
- **`backend/core/llm_service.py`** — LLM orchestration layer (prompt construction + API call)
- **`backend/models/schemas.py`** — Pydantic models (ElderlyClient, CaregiverEmployee, ServiceRequest)
- **`backend/data/`** — Static JSON files (clients.json, caregivers.json) loaded in-memory
- **`backend/scripts/generate_mock_data.py`** — Synthetic data generator (Faker + hardcoded edge-case personas)

### Frontend
- **`frontend/src/app/page.tsx`** — Main dashboard
- **`frontend/src/components/`** — ClientProfile, CaregiverCard, AIExplanation components
- Two-panel layout: left = client profile + request form, right = ranked caregiver cards with collapsible LLM explanations ("On-Demand Explanation" XUI pattern)

### Data Flow
```
Browser (Next.js) → POST /api/v1/match/generate → FastAPI → Matching Engine (Pass 1 + Pass 2)
→ Top 3 candidates → LLM Orchestration Layer → External LLM API → Response back to Browser
```

## API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/v1/data/seed` | Returns all clients + caregivers for frontend hydration |
| POST | `/api/v1/match/generate` | Triggers matching engine + LLM explanation pipeline |
| POST | `/api/v1/match/query` | Follow-up questions about a match (optional) |
| POST | `/api/v1/admin/reset` | Reloads pristine JSON data for demo reset |

### Match Request Payload
```json
{
  "client_id": "client_001",
  "requested_date": "2026-04-10",
  "requested_shift": "MORNING",
  "care_level": "HHA"
}
```

## Matching Engine Logic

### Pass 1: Hard Constraints (Elimination)
- Temporal availability (day + shift)
- Certification hierarchy: HHA > PCA > COMPANION (HHA can fulfill PCA, PCA cannot fulfill HHA)
- Language match (at least one shared language)
- Gender preference

### Pass 2: Weighted Scoring (0–100 scale)
```
Total = (Continuity × 35) + (Proximity × 30) + (Skill × 20) + (Rating × 15)
```
- **Continuity (35 pts)** — Binary: 35 if caregiver ID is in client's historical_caregivers, else 0
- **Proximity (30 pts)** — 30 for same neighborhood, degrades by adjacency matrix down to 5
- **Skill/Specialty (20 pts)** — 10 pts per matching special condition, capped at 20
- **Rating (15 pts)** — (rating / 5.0) × 15

Returns top 3 candidates with score breakdowns to the LLM layer.

## Domain Enumerations

| Category | Values |
|----------|--------|
| Care Levels | COMPANION, PCA, HHA, NURSING |
| Neighborhoods | Upper West Side, Upper East Side, Harlem, Chelsea, Lower East Side, Greenwich Village, Washington Heights |
| Certifications | HHA_CERTIFIED, PCA_CERTIFIED, CPR, DEMENTIA_SPECIALIST, HOYER_LIFT_TRAINED, ALZHEIMERS_CARE |
| Languages | English, Spanish, Mandarin, Russian, Yiddish, Polish, Italian |
| Shifts | MORNING, AFTERNOON, EVENING, OVERNIGHT |
| Transit Modes | SUBWAY, CAR, WALKING |

Synthetic dataset: 20 clients, 50 caregivers, Manhattan only.

## Domain Rules (Critical)

- **Certification hierarchy is a hard constraint** — zero tolerance for mismatches. HHA-required requests can only be fulfilled by HHA-certified caregivers. PCA cannot fulfill HHA.
- **Continuity of care** must be heavily prioritized per NYC Department for the Aging Standard 12.
- Use real NY DOH terminology: HHA (Home Health Aide), PCA (Personal Care Aide).
- LLM explanations must only reference data present in the provided JSON — no hallucinated facts. The LLM is a read-only summarization layer over deterministic output.
- If LLM API times out (>4s), return a hardcoded fallback explanation string.
- End-to-end latency target: <3.5 seconds.

## LLM Prompt Design

The system prompt constrains the LLM to:
- Explain matches in exactly 3–4 professional, empathetic sentences
- Highlight the most mathematically significant scoring factors
- NEVER invent skills, locations, transit modes, or traits not in the JSON payload
- MUST mention continuity of care when the continuity score > 0
- Include few-shot examples for format compliance

## Key Edge Cases
1. **"Proximity Trap"** — Geographically close candidate lacks required certification; must be filtered in Pass 1. Demo: Client 001 (Miriam Goldstein, UES, HHA required) → CG 001 (Sarah Jenkins, same neighborhood, PCA only) must be rejected in favor of CG 002 (Rachel Levy, UWS, HHA certified).
2. **"Continuity Override"** — Prior caregiver relationship overrides geographic advantage in scoring. Demo: Client 003 (Maria Hernandez) → CG 005 (Carmen Delgado, in historical_caregivers) gets +35 continuity bonus.

## Scoring Configuration Reference
```python
SCORING_WEIGHTS = {
    "CONTINUITY_BONUS": 35.0,
    "PROXIMITY_MAX": 30.0,
    "SKILL_MATCH_MAX": 20.0,
    "RATING_WEIGHT": 15.0
}

HARD_CONSTRAINTS = {
    "REQUIRE_LANGUAGE_MATCH": True,
    "REQUIRE_CERTIFICATION_HIERARCHY": True
}
```

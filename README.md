# Agentic AI Healthcare Assistant

Starter implementation for a healthcare assistant that:

- analyzes patient symptoms and vitals
- routes cases through specialized AI agents
- provides preliminary guidance
- escalates critical cases to doctors

## Architecture

- `frontend/`: React patient intake UI
- `backend/`: FastAPI API with LangGraph orchestration
- `Redis`: short-term memory for recent case state
- `PostgreSQL`: long-term persistence for patient cases

The backend includes four specialized agents:

1. `triage_agent`
2. `diagnosis_support_agent`
3. `risk_assessment_agent`
4. `doctor_escalation_agent`

## Quick Start With Docker

```bash
docker compose up --build
```

Frontend:

```text
http://127.0.0.1:5173
```

Backend:

```text
http://127.0.0.1:8000/docs
```

This starts:

- React frontend
- FastAPI backend
- Redis
- PostgreSQL

## Backend Run

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Optional environment variables:

```bash
REDIS_URL=redis://localhost:6379/0
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/healthcare_ai
```

If Redis or PostgreSQL are not configured, the app falls back to in-memory storage so the demo still runs.

## Frontend Run

```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`.

## Environment File

Copy `.env.example` to `.env` if you want to override defaults used by Docker Compose or local runs.

## Example API Request

```json
{
  "patient_id": "patient-1001",
  "symptoms": ["dizzy", "headache"],
  "vitals": {
    "systolic_bp": 150,
    "diastolic_bp": 95,
    "heart_rate": 110,
    "temperature_c": 36.8,
    "spo2": 98
  },
  "medical_history": ["Hypertension"]
}
```

## Example Outcome

For a patient reporting dizziness with `BP 150/95` and heart rate `110`, the system will:

- flag elevated blood pressure and tachycardia during triage
- score the case as higher risk
- provide preliminary guidance
- escalate to a doctor if the severity threshold is met

## Important Note

This is a demo starter for workflows and system design. It is not a medical device and should not be used for real clinical diagnosis or emergency decision-making.

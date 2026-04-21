from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .graph import process_patient_request, short_term_memory
from .llm import llm_status
from .models import CarePlanResponse, PatientRequest


app = FastAPI(
    title="Agentic Healthcare Assistant",
    version="0.1.0",
    description="FastAPI backend for a multi-agent healthcare triage assistant.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/llm/status")
def get_llm_status() -> dict[str, str | bool | None]:
    return llm_status()


@app.post("/api/v1/cases/analyze", response_model=CarePlanResponse)
def analyze_case(payload: PatientRequest) -> CarePlanResponse:
    return process_patient_request(payload)


@app.get("/api/v1/cases/{patient_id}/latest")
def latest_case(patient_id: str) -> dict | None:
    return short_term_memory.load(patient_id)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

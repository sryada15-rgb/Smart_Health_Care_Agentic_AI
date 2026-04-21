from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class SeverityLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class RoutingTarget(str, Enum):
    self_care = "self_care"
    nurse = "nurse"
    specialist = "specialist"
    doctor = "doctor"
    emergency = "emergency"


class Vitals(BaseModel):
    systolic_bp: int | None = Field(default=None, ge=50, le=250)
    diastolic_bp: int | None = Field(default=None, ge=30, le=150)
    heart_rate: int | None = Field(default=None, ge=20, le=250)
    temperature_c: float | None = Field(default=None, ge=30, le=45)
    spo2: int | None = Field(default=None, ge=50, le=100)


class PatientRequest(BaseModel):
    patient_id: str = Field(..., min_length=2, max_length=64)
    symptoms: list[str] = Field(default_factory=list)
    vitals: Vitals = Field(default_factory=Vitals)
    medical_history: list[str] = Field(default_factory=list)


class AgentResult(BaseModel):
    agent: str
    summary: str
    severity: SeverityLevel
    metadata: dict[str, Any] = Field(default_factory=dict)


class CarePlanResponse(BaseModel):
    patient_id: str
    priority: SeverityLevel
    route_to: RoutingTarget
    preliminary_guidance: list[str]
    escalate_to_doctor: bool
    alerts: list[str]
    agent_results: list[AgentResult]
    llm_provider: str | None = None
    llm_model: str | None = None

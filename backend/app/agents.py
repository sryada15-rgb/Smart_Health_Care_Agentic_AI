from __future__ import annotations

from typing import Any

from .llm import generate_case_note, llm_status
from .models import AgentResult, PatientRequest, RoutingTarget, SeverityLevel


EMERGENCY_SYMPTOMS = {
    "chest pain",
    "shortness of breath",
    "severe bleeding",
    "loss of consciousness",
    "stroke symptoms",
}


def _has_symptom(request: PatientRequest, target: str) -> bool:
    return any(target.lower() in symptom.lower() for symptom in request.symptoms)


def triage_agent(request: PatientRequest) -> AgentResult:
    severity = SeverityLevel.low
    reasons: list[str] = []

    if any(_has_symptom(request, item) for item in EMERGENCY_SYMPTOMS):
        severity = SeverityLevel.critical
        reasons.append("Emergency symptom pattern detected.")

    if request.vitals.systolic_bp and request.vitals.systolic_bp >= 180:
        severity = SeverityLevel.critical
        reasons.append("Systolic blood pressure is critically elevated.")
    elif request.vitals.systolic_bp and request.vitals.systolic_bp >= 140:
        severity = max(severity, SeverityLevel.high, key=_severity_rank)
        reasons.append("Blood pressure is elevated.")

    if request.vitals.heart_rate and request.vitals.heart_rate >= 120:
        severity = max(severity, SeverityLevel.high, key=_severity_rank)
        reasons.append("Heart rate suggests tachycardia.")

    if request.vitals.spo2 and request.vitals.spo2 <= 92:
        severity = SeverityLevel.critical
        reasons.append("Low oxygen saturation detected.")

    summary = " ".join(reasons) or "No immediate red flags found during triage."
    return AgentResult(
        agent="triage_agent",
        summary=summary,
        severity=severity,
        metadata={"matched_symptoms": request.symptoms},
    )


def diagnosis_support_agent(request: PatientRequest) -> AgentResult:
    suggestions: list[str] = []
    severity = SeverityLevel.medium

    if _has_symptom(request, "dizzy") and request.vitals.systolic_bp and request.vitals.systolic_bp >= 140:
        suggestions.append("Possible hypertension-related dizziness.")
        severity = SeverityLevel.high

    if _has_symptom(request, "fever") and _has_symptom(request, "cough"):
        suggestions.append("Respiratory infection pattern identified.")

    if _has_symptom(request, "headache") and request.vitals.systolic_bp and request.vitals.systolic_bp >= 160:
        suggestions.append("Headache with high blood pressure requires prompt review.")
        severity = SeverityLevel.high

    if not suggestions:
        suggestions.append("Symptoms require clinician review for differential diagnosis.")

    llm_note = generate_case_note(request, " ".join(suggestions))
    summary = " ".join(suggestions)
    metadata: dict[str, Any] = {"medical_history": request.medical_history}

    if llm_note:
        summary = f"{summary} LLM note: {llm_note['summary']}"
        metadata["llm_guidance"] = llm_note["guidance"]
        metadata["llm_enabled"] = True
        metadata["llm_provider"] = llm_status()["provider"]
        metadata["llm_model"] = llm_status()["model"]

    return AgentResult(
        agent="diagnosis_support_agent",
        summary=summary,
        severity=severity,
        metadata=metadata,
    )


def risk_assessment_agent(request: PatientRequest, triage: AgentResult) -> AgentResult:
    risk_factors = []
    score = 0

    if "heart disease" in [item.lower() for item in request.medical_history]:
        risk_factors.append("History of heart disease")
        score += 2

    if "diabetes" in [item.lower() for item in request.medical_history]:
        risk_factors.append("History of diabetes")
        score += 1

    if request.vitals.heart_rate and request.vitals.heart_rate >= 110:
        risk_factors.append("High heart rate")
        score += 2

    if request.vitals.systolic_bp and request.vitals.systolic_bp >= 150:
        risk_factors.append("High systolic blood pressure")
        score += 2

    if triage.severity in {SeverityLevel.high, SeverityLevel.critical}:
        score += 2

    if score >= 5:
        severity = SeverityLevel.high
    elif score >= 3:
        severity = SeverityLevel.medium
    else:
        severity = SeverityLevel.low

    summary = (
        f"Risk score {score}. " + ", ".join(risk_factors)
        if risk_factors
        else "Risk score 0. No major risk factors identified."
    )
    return AgentResult(
        agent="risk_assessment_agent",
        summary=summary,
        severity=severity,
        metadata={"risk_score": score, "risk_factors": risk_factors},
    )


def doctor_escalation_agent(
    request: PatientRequest,
    triage: AgentResult,
    risk: AgentResult,
) -> AgentResult:
    escalate = triage.severity == SeverityLevel.critical or risk.severity == SeverityLevel.high

    route_to = RoutingTarget.doctor
    if triage.severity == SeverityLevel.critical:
        route_to = RoutingTarget.emergency
    elif risk.severity == SeverityLevel.medium:
        route_to = RoutingTarget.nurse
    elif triage.severity == SeverityLevel.low and risk.severity == SeverityLevel.low:
        route_to = RoutingTarget.self_care

    summary = (
        "Immediate physician review required."
        if escalate
        else "Can be routed to a lower-acuity care path."
    )

    return AgentResult(
        agent="doctor_escalation_agent",
        summary=summary,
        severity=SeverityLevel.high if escalate else SeverityLevel.low,
        metadata={"escalate": escalate, "route_to": route_to.value},
    )


def _severity_rank(level: SeverityLevel) -> int:
    order = {
        SeverityLevel.low: 0,
        SeverityLevel.medium: 1,
        SeverityLevel.high: 2,
        SeverityLevel.critical: 3,
    }
    return order[level]


def calculate_priority(*results: AgentResult) -> SeverityLevel:
    return max((item.severity for item in results), key=_severity_rank)


def build_guidance(request: PatientRequest, priority: SeverityLevel) -> list[str]:
    guidance = [
        "This assistant provides preliminary support and does not replace a licensed clinician.",
        "Keep monitoring symptoms and seek urgent care if they worsen.",
    ]

    if priority in {SeverityLevel.high, SeverityLevel.critical}:
        guidance.append("A clinician should review this case as soon as possible.")

    if request.vitals.systolic_bp and request.vitals.systolic_bp >= 140:
        guidance.append("Rest, avoid exertion, and recheck your blood pressure if possible.")

    if request.vitals.heart_rate and request.vitals.heart_rate >= 100:
        guidance.append("Sit down, hydrate if appropriate, and avoid strenuous activity.")

    return guidance

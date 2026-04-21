from __future__ import annotations

from typing import Any, Callable, TypedDict

try:
    from langgraph.graph import END, StateGraph
except Exception:
    END = "__end__"

    class _CompiledGraph:
        def __init__(
            self,
            entry_point: str,
            nodes: dict[str, Callable[[dict[str, Any]], dict[str, Any]]],
            edges: dict[str, str],
        ) -> None:
            self.entry_point = entry_point
            self.nodes = nodes
            self.edges = edges

        def invoke(self, state: dict[str, Any]) -> dict[str, Any]:
            current = self.entry_point
            while current != END:
                state = self.nodes[current](state)
                current = self.edges[current]
            return state

    class StateGraph:
        def __init__(self, _state_type: type) -> None:
            self._nodes: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {}
            self._edges: dict[str, str] = {}
            self._entry_point: str | None = None

        def add_node(
            self,
            name: str,
            func: Callable[[dict[str, Any]], dict[str, Any]],
        ) -> None:
            self._nodes[name] = func

        def set_entry_point(self, name: str) -> None:
            self._entry_point = name

        def add_edge(self, source: str, target: str) -> None:
            self._edges[source] = target

        def compile(self) -> _CompiledGraph:
            if self._entry_point is None:
                raise ValueError("Entry point must be set before compiling the graph.")
            return _CompiledGraph(self._entry_point, self._nodes, self._edges)

from .agents import (
    build_guidance,
    calculate_priority,
    diagnosis_support_agent,
    doctor_escalation_agent,
    risk_assessment_agent,
    triage_agent,
)
from .llm import llm_status
from .memory import PostgresLongTermStorage, RedisShortTermMemory
from .models import AgentResult, CarePlanResponse, PatientRequest, RoutingTarget


class HealthcareState(TypedDict, total=False):
    request: PatientRequest
    triage: AgentResult
    diagnosis: AgentResult
    risk: AgentResult
    escalation: AgentResult
    response: CarePlanResponse


short_term_memory = RedisShortTermMemory()
long_term_storage = PostgresLongTermStorage()


def _run_triage(state: HealthcareState) -> HealthcareState:
    return {"triage": triage_agent(state["request"])}


def _run_diagnosis(state: HealthcareState) -> HealthcareState:
    return {"diagnosis": diagnosis_support_agent(state["request"])}


def _run_risk(state: HealthcareState) -> HealthcareState:
    return {"risk": risk_assessment_agent(state["request"], state["triage"])}


def _run_escalation(state: HealthcareState) -> HealthcareState:
    return {
        "escalation": doctor_escalation_agent(
            state["request"],
            state["triage"],
            state["risk"],
        )
    }


def _finalize(state: HealthcareState) -> HealthcareState:
    request = state["request"]
    triage = state["triage"]
    diagnosis = state["diagnosis"]
    risk = state["risk"]
    escalation = state["escalation"]
    priority = calculate_priority(triage, diagnosis, risk, escalation)
    route_to = RoutingTarget(escalation.metadata["route_to"])

    alerts: list[str] = []
    if escalation.metadata["escalate"]:
        alerts.append("Doctor escalation triggered.")
    if route_to == RoutingTarget.emergency:
        alerts.append("Emergency services pathway recommended.")

    guidance = build_guidance(request, priority)
    llm_guidance = diagnosis.metadata.get("llm_guidance")
    if isinstance(llm_guidance, str) and llm_guidance.strip():
        guidance.append(llm_guidance.strip())

    status = llm_status()

    response = CarePlanResponse(
        patient_id=request.patient_id,
        priority=priority,
        route_to=route_to,
        preliminary_guidance=guidance,
        escalate_to_doctor=bool(escalation.metadata["escalate"]),
        alerts=alerts,
        agent_results=[triage, diagnosis, risk, escalation],
        llm_provider=status["provider"],
        llm_model=status["model"],
    )

    short_term_memory.save(request.patient_id, response.model_dump(mode="json"))
    long_term_storage.persist_case(response.model_dump(mode="json"))
    return {"response": response}


def build_healthcare_graph():
    graph = StateGraph(HealthcareState)
    graph.add_node("run_triage", _run_triage)
    graph.add_node("run_diagnosis", _run_diagnosis)
    graph.add_node("run_risk", _run_risk)
    graph.add_node("run_escalation", _run_escalation)
    graph.add_node("finalize_response", _finalize)

    graph.set_entry_point("run_triage")
    graph.add_edge("run_triage", "run_diagnosis")
    graph.add_edge("run_diagnosis", "run_risk")
    graph.add_edge("run_risk", "run_escalation")
    graph.add_edge("run_escalation", "finalize_response")
    graph.add_edge("finalize_response", END)
    return graph.compile()


healthcare_graph = build_healthcare_graph()


def process_patient_request(request: PatientRequest) -> CarePlanResponse:
    final_state = healthcare_graph.invoke({"request": request})
    return final_state["response"]

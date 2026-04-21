# Speaker Notes: Smart Health Care Agentic AI

Presented by **Srujana Y**

Use these notes with:

[Smart_Health_Care_Agentic_AI_Project_Presentation.pptx](c:/Users/sruja/OneDrive/AI_ML/Agentic_AI/Smart_Health_Care_Agentic_AI_Project_Presentation.pptx)

---

## Slide 1: Smart Health Care Agentic AI

Good morning everyone. My name is Srujana Y, and today I am presenting my project, Smart Health Care Agentic AI.

This project is an AI-powered healthcare assistant that helps analyze patient symptoms, route cases through specialized agents, provide preliminary guidance, and escalate critical cases to doctors.

The main idea is to use Agentic AI instead of a single chatbot. In this system, multiple agents work together, and each agent has a specific responsibility.

The project uses React for the frontend, FastAPI for the backend, LangGraph for agent orchestration, Redis for short-term memory, PostgreSQL for long-term storage, Docker for deployment, and OpenRouter free models as an optional LLM layer.

---

## Slide 2: Problem Statement

Healthcare systems receive many patient queries and symptom reports every day.

Doctors cannot review every request immediately, especially when there are many low-risk and high-risk cases coming in at the same time.

Because of this, urgent cases may get delayed, and doctors may spend time reviewing cases that could have been filtered or prioritized earlier.

So the problem I am addressing is how to provide faster and safer initial triage using an AI-assisted system.

This system is not meant to replace doctors. It is meant to support them by prioritizing and routing cases more efficiently.

---

## Slide 3: Project Goal

The goal of this project is to build an AI-powered healthcare assistant that can analyze patient information and route cases intelligently.

The patient provides symptoms, vital signs, and medical history. The system then processes this information through multiple specialized agents.

The system provides preliminary guidance to the patient and identifies whether the case needs doctor review or emergency attention.

The most important goal is safe escalation. If the case looks serious, the system should not just give general advice. It should escalate the case to a doctor or emergency workflow.

---

## Slide 4: Tech Stack

This slide shows the technology stack used in the project.

For the frontend, I used React with Vite. This provides the patient interface where symptoms, vitals, and medical history are entered.

For the backend, I used FastAPI. It receives the patient request, validates the data, and returns the final care-plan response.

For agent orchestration, I used LangGraph. LangGraph controls the workflow between different agents, such as triage, risk assessment, and doctor escalation.

Redis is used for short-term memory, which stores the most recent case context. PostgreSQL is used for long-term storage of patient case records.

Docker Compose is used to run all services together: frontend, backend, Redis, and PostgreSQL.

In the current demo version, I also integrated OpenRouter with the free router model. This allows the system to add an LLM-generated clinical note without changing the main rule-based routing logic.

---

## Slide 5: System Architecture

This is the overall system architecture.

First, the patient enters data through the React frontend. This includes symptoms, blood pressure, heart rate, temperature, oxygen level, and medical history.

The frontend sends this data to the FastAPI backend through an API endpoint.

The backend validates the request using Pydantic models and then passes the data to the LangGraph workflow.

LangGraph runs the case through the specialized agents. After the agents complete their tasks, the final response is created.

The diagnosis support stage can optionally call OpenRouter free models to generate a short natural-language note and additional plain-language guidance.

The routing decision itself still remains deterministic and rule-based. This is important because escalation to doctor or emergency care should not depend only on an LLM response.

The result is saved in Redis for short-term access and PostgreSQL for long-term storage. Finally, the response is sent back to the frontend and displayed to the user.

---

## Slide 6: Multi-Agent Workflow

This slide explains how the agents work together.

The first agent is the Triage Agent. It checks the severity of the symptoms and looks for red flags such as chest pain, low oxygen level, very high blood pressure, or high heart rate.

The second agent is the Diagnosis Support Agent. It looks for symptom patterns, such as dizziness combined with high blood pressure.

The third agent is the Risk Assessment Agent. It calculates urgency using vitals and medical history.

The final agent is the Doctor Escalation Agent. It decides whether the patient should be routed to self-care, nurse review, doctor review, or emergency care.

This multi-agent approach makes the system modular and easier to explain compared to a single chatbot.

---

## Slide 7: Frontend Interface

This slide shows the frontend interface of the project.

The patient can enter symptoms, medical history, and vital signs in a simple form.

After submitting the case, the response panel shows the system result. It includes priority level, route, alerts, preliminary guidance, agent decisions, and the active LLM model when the optional integration is enabled.

This is useful because the user can see not only the final output, but also how each agent contributed to the decision.

For example, the triage agent may flag high blood pressure, the risk agent may calculate high urgency, and the escalation agent may route the case to doctor review.

---

## Slide 8: Example Patient Case

This slide shows an example case.

The patient says: “I feel dizzy, my BP is 150 over 95, and my heart rate is 110.”

The system receives this input and first sends it to the Triage Agent. The Triage Agent detects elevated blood pressure and tachycardia, which means a high heart rate.

Then the Risk Assessment Agent marks the case as high priority because both the blood pressure and heart rate are concerning.

Finally, the Doctor Escalation Agent routes the case for doctor review.

This example shows how the system uses both symptoms and vitals together to make a safer routing decision.

---

## Slide 9: Key Benefits

The first benefit is faster triage. The system can quickly analyze incoming patient reports and identify which cases need attention.

The second benefit is reduced doctor workload. Doctors can focus more on urgent or complex cases instead of reviewing every low-risk query manually.

The third benefit is scalability. Since the system is modular, more agents or services can be added later.

The fourth benefit is transparency. The frontend shows the agent decisions, so the reasoning path is easier to explain and review.

Overall, the project demonstrates how Agentic AI can support healthcare workflows in a structured and scalable way.

---

## Slide 10: Future Scope

There are several future improvements possible for this project.

First, the current OpenRouter free-model integration can be upgraded to more reliable paid models or healthcare-tuned models for better consistency and latency.

Second, vector search can be added to retrieve relevant medical knowledge from trusted sources.

Third, Kafka can be used for real-time event streaming, especially in large healthcare systems with many incoming requests.

Fourth, monitoring can be added to track model performance, safety, latency, and data drift.

Finally, stronger medical guardrails and validation would be needed before using this type of system in a real healthcare environment.

---

## Slide 11: Demo Flow / Viva

For the demo, I can run the project either with Docker Compose or locally through the VS Code terminal.

Then I open the frontend at `http://127.0.0.1:5173`.

I enter a sample patient case, such as dizziness with blood pressure 150 over 95 and heart rate 110.

After submitting the case, I show the result on the frontend, including priority, route, alerts, guidance, agent decisions, and the OpenRouter model label.

Then I explain how the backend processed the request: FastAPI received the data, LangGraph orchestrated the workflow, the rule-based agents determined the route, and OpenRouter added a short narrative note.

To conclude, this project shows how Agentic AI can be used to make healthcare triage faster, safer, and more scalable.

---

## Short Closing Statement

To conclude, Smart Health Care Agentic AI is a multi-agent healthcare support system that analyzes patient symptoms, assesses risk, and routes cases intelligently.

It helps reduce doctor workload, speeds up triage, and provides a scalable foundation for future healthcare AI applications.

Thank you.

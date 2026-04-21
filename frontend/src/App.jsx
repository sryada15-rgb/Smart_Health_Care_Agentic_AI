import { useState } from "react";

const apiBase = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const initialForm = {
  patient_id: "patient-1001",
  symptoms: "I feel dizzy, mild headache",
  medical_history: "Hypertension",
  vitals: {
    systolic_bp: 150,
    diastolic_bp: 95,
    heart_rate: 110,
    temperature_c: 36.8,
    spo2: 98
  }
};

export default function App() {
  const [form, setForm] = useState(initialForm);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const updateVital = (key, value) => {
    setForm((current) => ({
      ...current,
      vitals: {
        ...current.vitals,
        [key]: value === "" ? null : Number(value)
      }
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${apiBase}/api/v1/cases/analyze`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          patient_id: form.patient_id,
          symptoms: form.symptoms
            .split(",")
            .map((item) => item.trim())
            .filter(Boolean),
          medical_history: form.medical_history
            .split(",")
            .map((item) => item.trim())
            .filter(Boolean),
          vitals: form.vitals
        })
      });

      if (!response.ok) {
        throw new Error("The backend could not analyze this case.");
      }

      const payload = await response.json();
      setResult(payload);
    } catch (submissionError) {
      setError(submissionError.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-shell">
      <section className="hero-card">
        <p className="eyebrow">Agentic Healthcare Assistant</p>
        <h1>AI-assisted patient triage with orchestrated specialist agents</h1>
        <p className="hero-copy">
          Capture symptoms, vitals, and medical history, then route the case
          through triage, diagnosis support, risk scoring, and doctor escalation.
        </p>
      </section>

      <main className="content-grid">
        <form className="panel" onSubmit={handleSubmit}>
          <h2>Patient Intake</h2>

          <label>
            Patient ID
            <input
              value={form.patient_id}
              onChange={(event) =>
                setForm((current) => ({ ...current, patient_id: event.target.value }))
              }
            />
          </label>

          <label>
            Symptoms
            <textarea
              rows="4"
              value={form.symptoms}
              onChange={(event) =>
                setForm((current) => ({ ...current, symptoms: event.target.value }))
              }
            />
          </label>

          <label>
            Medical History
            <textarea
              rows="3"
              value={form.medical_history}
              onChange={(event) =>
                setForm((current) => ({
                  ...current,
                  medical_history: event.target.value
                }))
              }
            />
          </label>

          <div className="vitals-grid">
            <label>
              Systolic BP
              <input
                type="number"
                value={form.vitals.systolic_bp ?? ""}
                onChange={(event) => updateVital("systolic_bp", event.target.value)}
              />
            </label>

            <label>
              Diastolic BP
              <input
                type="number"
                value={form.vitals.diastolic_bp ?? ""}
                onChange={(event) => updateVital("diastolic_bp", event.target.value)}
              />
            </label>

            <label>
              Heart Rate
              <input
                type="number"
                value={form.vitals.heart_rate ?? ""}
                onChange={(event) => updateVital("heart_rate", event.target.value)}
              />
            </label>

            <label>
              Temperature C
              <input
                type="number"
                step="0.1"
                value={form.vitals.temperature_c ?? ""}
                onChange={(event) => updateVital("temperature_c", event.target.value)}
              />
            </label>

            <label>
              SpO2
              <input
                type="number"
                value={form.vitals.spo2 ?? ""}
                onChange={(event) => updateVital("spo2", event.target.value)}
              />
            </label>
          </div>

          <button type="submit" disabled={loading}>
            {loading ? "Analyzing..." : "Analyze Case"}
          </button>

          {error ? <p className="error-text">{error}</p> : null}
        </form>

        <section className="panel results-panel">
          <h2>System Response</h2>
          {result ? (
            <>
              <div className="badge-row">
                <span className={`badge priority-${result.priority}`}>{result.priority}</span>
                <span className="badge route-badge">{result.route_to}</span>
                {result.llm_model ? (
                  <span className="badge route-badge">{result.llm_model}</span>
                ) : null}
              </div>

              <div className="result-group">
                <h3>Guidance</h3>
                {result.preliminary_guidance.map((item) => (
                  <p key={item}>{item}</p>
                ))}
              </div>

              <div className="result-group">
                <h3>Alerts</h3>
                {result.alerts.length ? (
                  result.alerts.map((item) => <p key={item}>{item}</p>)
                ) : (
                  <p>No alerts triggered.</p>
                )}
              </div>

              <div className="result-group">
                <h3>Agent Decisions</h3>
                {result.agent_results.map((item) => (
                  <article key={item.agent} className="agent-card">
                    <div className="agent-head">
                      <strong>{item.agent}</strong>
                      <span className={`mini-badge priority-${item.severity}`}>
                        {item.severity}
                      </span>
                    </div>
                    <p>{item.summary}</p>
                  </article>
                ))}
              </div>
            </>
          ) : (
            <p className="placeholder-text">
              Submit a patient case to see how the agents collaborate.
            </p>
          )}
        </section>
      </main>
    </div>
  );
}

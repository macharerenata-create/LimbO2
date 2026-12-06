import { useEffect, useState } from "react";
import { api, formatDateTime } from "../api.js";
import AlertBadge from "./AlertBadge.jsx";

export default function Dashboard({ token, go, onAuthError, user }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/api/dashboard", { token })
      .then(setData)
      .catch((e) => { setError(e.message); onAuthError(e); });
  }, [token, onAuthError]);

  return (
    <section>
      <header className="page-header">
        <div>
          <h1>Welcome, {user.full_name}</h1>
          <p className="muted">Overview of your monitored patients</p>
        </div>
        <button className="btn btn-primary" onClick={() => go({ name: "measure" })}>
          + New measurement
        </button>
      </header>

      {error && <div className="alert alert-critical">{error}</div>}
      {!data && !error && <p className="muted">Loading…</p>}

      {data && (
        <>
          <div className="stats">
            <Stat label="Patients" value={data.patients} />
            <Stat label="Measurements" value={data.measurements} />
            <Stat label="Critical alerts" value={data.critical_alerts} tone="critical" />
            <Stat label="Warnings" value={data.warning_alerts} tone="warning" />
          </div>

          <div className="card">
            <h2>Recent alerts</h2>
            {data.recent_alerts.length === 0 ? (
              <p className="muted">No alerts. All recorded values are within the configured ranges.</p>
            ) : (
              <ul className="alert-list">
                {data.recent_alerts.map((a) => (
                  <li key={a.measurement_id} onClick={() => go({ name: "patient", id: a.patient_id })}>
                    <div className="alert-row-head">
                      <AlertBadge level={a.alert_level} />
                      <strong>{a.patient_code}</strong>
                      <span className="muted">{a.site} · StO₂ {a.sto2}% · {formatDateTime(a.measured_at)}</span>
                    </div>
                    <div className="small">{a.alerts.join(" ")}</div>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {data.patients === 0 && (
            <div className="card empty">
              <p>Start by registering your first patient.</p>
              <button className="btn btn-primary" onClick={() => go({ name: "patients" })}>Add patient</button>
            </div>
          )}
        </>
      )}
    </section>
  );
}

function Stat({ label, value, tone }) {
  return (
    <div className={"stat" + (tone ? ` stat-${tone}` : "")}>
      <div className="stat-value">{value}</div>
      <div className="stat-label">{label}</div>
    </div>
  );
}

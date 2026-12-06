import { useEffect, useState } from "react";
import { api, formatDateTime } from "../api.js";
import AlertBadge from "./AlertBadge.jsx";

const EMPTY = { code: "", age: "", sex: "F", injury: "", monitored_limb: "" };

export default function Patients({ token, go, onAuthError }) {
  const [patients, setPatients] = useState(null);
  const [sites, setSites] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(EMPTY);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");

  function load() {
    api("/api/patients", { token })
      .then(setPatients)
      .catch((e) => { setError(e.message); onAuthError(e); });
  }

  useEffect(() => {
    load();
    api("/api/patients/limb-sites", { token }).then(setSites).catch(onAuthError);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  async function save(e) {
    e.preventDefault();
    setError("");
    try {
      const p = await api("/api/patients", {
        method: "POST",
        token,
        body: { ...form, age: Number(form.age) },
      });
      setForm(EMPTY);
      setShowForm(false);
      go({ name: "patient", id: p.id });
    } catch (err) {
      setError(err.message);
      onAuthError(err);
    }
  }

  const shown = (patients || []).filter((p) =>
    (p.code + " " + p.injury).toLowerCase().includes(query.toLowerCase())
  );

  return (
    <section>
      <header className="page-header">
        <div>
          <h1>Patients</h1>
          <p className="muted">Pseudonymous codes only — never enter names or ID numbers.</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>
          {showForm ? "Cancel" : "+ Add patient"}
        </button>
      </header>

      {error && <div className="alert alert-critical">{error}</div>}

      {showForm && (
        <form className="card form form-grid" onSubmit={save}>
          <label>
            Patient code
            <input required maxLength={30} placeholder="P005" value={form.code} onChange={set("code")} />
          </label>
          <label>
            Age
            <input required type="number" min="0" max="120" value={form.age} onChange={set("age")} />
          </label>
          <label>
            Sex
            <select value={form.sex} onChange={set("sex")}>
              <option value="F">Female</option>
              <option value="M">Male</option>
              <option value="O">Other</option>
            </select>
          </label>
          <label>
            Monitored limb
            <select required value={form.monitored_limb} onChange={set("monitored_limb")}>
              <option value="" disabled>Select…</option>
              {sites.map((s) => <option key={s}>{s}</option>)}
            </select>
          </label>
          <label className="span-2">
            Injury / reason for monitoring
            <input maxLength={200} placeholder="e.g. Closed tibial shaft fracture" value={form.injury} onChange={set("injury")} />
          </label>
          <div className="span-2">
            <button className="btn btn-primary">Save patient</button>
          </div>
        </form>
      )}

      <div className="card">
        <input
          className="search"
          placeholder="Search by code or injury…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        {!patients ? (
          <p className="muted">Loading…</p>
        ) : shown.length === 0 ? (
          <p className="muted">No patients yet.</p>
        ) : (
          <table className="table clickable">
            <thead>
              <tr>
                <th>Patient ID</th><th>Age</th><th>Sex</th><th>Monitored limb</th>
                <th>Last StO₂</th><th>Last measurement</th><th>Status</th>
              </tr>
            </thead>
            <tbody>
              {shown.map((p) => (
                <tr key={p.id} onClick={() => go({ name: "patient", id: p.id })}>
                  <td><strong>{p.code}</strong></td>
                  <td>{p.age}</td>
                  <td>{p.sex}</td>
                  <td>{p.monitored_limb}</td>
                  <td>{p.last_sto2 != null ? `${p.last_sto2}%` : "—"}</td>
                  <td>{p.last_measurement_at ? formatDateTime(p.last_measurement_at) : "—"}</td>
                  <td><AlertBadge level={p.last_alert_level} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </section>
  );
}

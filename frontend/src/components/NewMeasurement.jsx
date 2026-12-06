import { useEffect, useState } from "react";
import { api, toLocalInputValue } from "../api.js";
import AlertBadge from "./AlertBadge.jsx";

export default function NewMeasurement({ token, go, onAuthError, patientId }) {
  const [patients, setPatients] = useState([]);
  const [sites, setSites] = useState([]);
  const [form, setForm] = useState({
    patient_id: patientId ? String(patientId) : "",
    measured_at: toLocalInputValue(),
    site: "",
    sto2: "",
    contralateral_sto2: "",
    notes: "",
  });
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api("/api/patients", { token }).then(setPatients).catch((e) => { setError(e.message); onAuthError(e); });
    api("/api/patients/limb-sites", { token }).then(setSites).catch(onAuthError);
  }, [token, onAuthError]);

  // Default the site to the patient's monitored limb
  useEffect(() => {
    const p = patients.find((x) => String(x.id) === form.patient_id);
    if (p && !form.site) setForm((f) => ({ ...f, site: p.monitored_limb }));
  }, [patients, form.patient_id, form.site]);

  const set = (k) => (e) => {
    setResult(null);
    setForm({ ...form, [k]: e.target.value, ...(k === "patient_id" ? { site: "" } : {}) });
  };

  async function save(e) {
    e.preventDefault();
    setError("");
    setResult(null);
    setBusy(true);
    try {
      const m = await api(`/api/patients/${form.patient_id}/measurements`, {
        method: "POST",
        token,
        body: {
          measured_at: new Date(form.measured_at).toISOString(),
          site: form.site,
          sto2: Number(form.sto2),
          contralateral_sto2: form.contralateral_sto2 === "" ? null : Number(form.contralateral_sto2),
          notes: form.notes,
        },
      });
      setResult(m);
      setForm((f) => ({ ...f, sto2: "", contralateral_sto2: "", notes: "", measured_at: toLocalInputValue() }));
    } catch (err) {
      setError(err.message);
      onAuthError(err);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section>
      <header className="page-header">
        <div>
          <h1>New measurement</h1>
          <p className="muted">Manual entry of tissue oxygenation (StO₂, %)</p>
        </div>
      </header>

      {patients.length === 0 && (
        <div className="card empty">
          <p>Register a patient before entering measurements.</p>
          <button className="btn btn-primary" onClick={() => go({ name: "patients" })}>Go to patients</button>
        </div>
      )}

      {patients.length > 0 && (
        <form className="card form form-grid" onSubmit={save}>
          <label>
            Patient
            <select required value={form.patient_id} onChange={set("patient_id")}>
              <option value="" disabled>Select…</option>
              {patients.map((p) => (
                <option key={p.id} value={p.id}>{p.code} — {p.injury || p.monitored_limb}</option>
              ))}
            </select>
          </label>
          <label>
            Date and time
            <input
              required
              type="datetime-local"
              max={toLocalInputValue()}
              value={form.measured_at}
              onChange={set("measured_at")}
            />
          </label>
          <label>
            Measurement site
            <select required value={form.site} onChange={set("site")}>
              <option value="" disabled>Select…</option>
              {sites.map((s) => <option key={s}>{s}</option>)}
            </select>
          </label>
          <label>
            Tissue oxygenation value — StO₂ (%)
            <input required type="number" step="0.1" placeholder="e.g. 72" value={form.sto2} onChange={set("sto2")} />
          </label>
          <label>
            <span>Contralateral (uninjured) limb StO₂ (%) <span className="muted">— optional</span></span>
            <input type="number" step="0.1" placeholder="e.g. 68" value={form.contralateral_sto2} onChange={set("contralateral_sto2")} />
          </label>
          <label>
            Notes
            <input maxLength={1000} placeholder="Clinical context, device used…" value={form.notes} onChange={set("notes")} />
          </label>

          {error && <div className="alert alert-critical span-2">{error}</div>}

          {result && (
            <div className={`alert alert-${result.alert_level} span-2`}>
              <div className="alert-row-head">
                <AlertBadge level={result.alert_level} />
                <strong>Measurement saved: StO₂ {result.sto2}%</strong>
              </div>
              {result.alerts.length > 0 ? (
                <ul>{result.alerts.map((a) => <li key={a}>{a}</li>)}</ul>
              ) : (
                <div>Within the configured ranges.</div>
              )}
              <button type="button" className="link" onClick={() => go({ name: "patient", id: result.patient_id })}>
                View history →
              </button>
            </div>
          )}

          <div className="span-2">
            <button className="btn btn-primary" disabled={busy}>{busy ? "Saving…" : "Save measurement"}</button>
          </div>
        </form>
      )}

      <p className="disclaimer">
        Alerts are prompts to re-assess the patient, not a diagnosis. LimbO2 complements clinical assessment.
      </p>
    </section>
  );
}

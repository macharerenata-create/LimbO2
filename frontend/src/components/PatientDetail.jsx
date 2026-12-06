import { useEffect, useMemo, useState } from "react";
import { api, formatDateTime } from "../api.js";
import AlertBadge from "./AlertBadge.jsx";
import TrendChart from "./TrendChart.jsx";

export default function PatientDetail({ token, go, onAuthError, patientId }) {
  const [patient, setPatient] = useState(null);
  const [rows, setRows] = useState(null);
  const [site, setSite] = useState("");
  const [error, setError] = useState("");

  function load() {
    api(`/api/patients/${patientId}`, { token })
      .then((p) => { setPatient(p); setSite((s) => s || p.monitored_limb); })
      .catch((e) => { setError(e.message); onAuthError(e); });
    api(`/api/patients/${patientId}/measurements`, { token })
      .then(setRows)
      .catch((e) => { setError(e.message); onAuthError(e); });
  }

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(load, [patientId, token]);

  const sitesWithData = useMemo(() => [...new Set((rows || []).map((r) => r.site))], [rows]);
  // If the monitored limb has no data yet, show a site that does
  useEffect(() => {
    if (sitesWithData.length && !sitesWithData.includes(site)) setSite(sitesWithData[0]);
  }, [sitesWithData, site]);

  const siteRows = useMemo(() => (rows || []).filter((r) => r.site === site), [rows, site]);

  async function exportCsv() {
    try {
      const res = await api(`/api/patients/${patientId}/measurements/export`, { token, raw: true });
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `LimbO2_${patient.code}_measurements.csv`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      setError(e.message);
      onAuthError(e);
    }
  }

  async function removeMeasurement(id) {
    try {
      await api(`/api/measurements/${id}`, { method: "DELETE", token });
      load();
    } catch (e) {
      setError(e.message);
      onAuthError(e);
    }
  }

  async function removePatient() {
    try {
      await api(`/api/patients/${patientId}`, { method: "DELETE", token });
      go({ name: "patients" });
    } catch (e) {
      setError(e.message);
      onAuthError(e);
    }
  }

  if (error && !patient) return <div className="alert alert-critical">{error}</div>;
  if (!patient || !rows) return <p className="muted">Loading…</p>;

  const latest = siteRows[siteRows.length - 1];

  return (
    <section>
      <header className="page-header">
        <div>
          <button className="link" onClick={() => go({ name: "patients" })}>← Patients</button>
          <h1>
            {patient.code} <AlertBadge level={patient.last_alert_level} />
          </h1>
          <p className="muted">
            {patient.age} y · {patient.sex} · {patient.injury || "No injury recorded"} · Monitored: {patient.monitored_limb}
          </p>
        </div>
        <div className="actions">
          <button className="btn" onClick={exportCsv} disabled={rows.length === 0}>Export CSV</button>
          <button className="btn btn-primary" onClick={() => go({ name: "measure", id: patient.id })}>
            + New measurement
          </button>
        </div>
      </header>

      {error && <div className="alert alert-critical">{error}</div>}

      <div className="card">
        <div className="card-head">
          <h2>Measurement history</h2>
          {sitesWithData.length > 1 && (
            <select value={site} onChange={(e) => setSite(e.target.value)}>
              {sitesWithData.map((s) => <option key={s}>{s}</option>)}
            </select>
          )}
        </div>
        {siteRows.length === 0 ? (
          <p className="muted">No measurements for {site} yet.</p>
        ) : (
          <>
            {latest && latest.alerts.length > 0 && (
              <div className={`alert alert-${latest.alert_level}`}>
                <strong>Latest reading:</strong> {latest.alerts.join(" ")}
              </div>
            )}
            <TrendChart rows={siteRows} />
          </>
        )}
      </div>

      <div className="card">
        <h2>Records</h2>
        {rows.length === 0 ? (
          <p className="muted">No records.</p>
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>Date</th><th>Site</th><th>StO₂</th><th>Contralateral</th><th>Status</th><th>Notes</th><th></th>
              </tr>
            </thead>
            <tbody>
              {[...rows].reverse().map((m) => (
                <tr key={m.id} title={m.alerts.join(" ")}>
                  <td>{formatDateTime(m.measured_at)}</td>
                  <td>{m.site}</td>
                  <td><strong>{m.sto2}%</strong></td>
                  <td>{m.contralateral_sto2 != null ? `${m.contralateral_sto2}%` : "—"}</td>
                  <td><AlertBadge level={m.alert_level} /></td>
                  <td className="small">{m.notes}</td>
                  <td>
                    <button
                      className="link danger"
                      onClick={() => { if (window.confirm("Delete this measurement?")) removeMeasurement(m.id); }}
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <button
        className="link danger"
        onClick={() => {
          if (window.confirm(`Delete patient ${patient.code} and all measurements?`)) removePatient();
        }}
      >
        Delete patient
      </button>
    </section>
  );
}

import { useState } from "react";
import { api, saveSession } from "../api.js";

export default function Login({ onLogin }) {
  const [mode, setMode] = useState("login"); // login | register
  const [form, setForm] = useState({ email: "", password: "", full_name: "", role: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const data =
        mode === "login"
          ? await api("/api/auth/login", {
              method: "POST",
              body: { email: form.email, password: form.password },
            })
          : await api("/api/auth/register", {
              method: "POST",
              body: {
                email: form.email,
                password: form.password,
                full_name: form.full_name,
                role: form.role || "clinician",
              },
            });
      onLogin(saveSession(data));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="brand brand-lg">
          Limb<span>O</span><sub>2</sub>
        </div>
        <p className="muted center">Tissue oxygenation monitoring for limb perfusion follow-up</p>

        <form onSubmit={submit} className="form">
          {mode === "register" && (
            <>
              <label>
                Full name
                <input required minLength={2} value={form.full_name} onChange={set("full_name")} />
              </label>
              <label>
                Role
                <input placeholder="e.g. Emergency physician, Nurse" value={form.role} onChange={set("role")} />
              </label>
            </>
          )}
          <label>
            Email
            <input type="email" required autoComplete="username" value={form.email} onChange={set("email")} />
          </label>
          <label>
            Password
            <input
              type="password"
              required
              minLength={mode === "register" ? 8 : 1}
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              value={form.password}
              onChange={set("password")}
            />
          </label>
          {mode === "register" && <small className="muted">At least 8 characters.</small>}
          {error && <div className="alert alert-critical">{error}</div>}
          <button className="btn btn-primary" disabled={busy}>
            {busy ? "Please wait…" : mode === "login" ? "Log in" : "Create account"}
          </button>
        </form>

        <p className="center small">
          {mode === "login" ? (
            <>No account? <button className="link" onClick={() => { setMode("register"); setError(""); }}>Create one</button></>
          ) : (
            <>Already registered? <button className="link" onClick={() => { setMode("login"); setError(""); }}>Log in</button></>
          )}
        </p>
        <p className="disclaimer">
          Research prototype. LimbO2 complements, and does not replace, clinical assessment.
          Use pseudonymous patient codes only.
        </p>
      </div>
    </div>
  );
}

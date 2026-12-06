import { useCallback, useState } from "react";
import { clearSession, getSession } from "./api.js";
import Login from "./components/Login.jsx";
import Layout from "./components/Layout.jsx";
import Dashboard from "./components/Dashboard.jsx";
import Patients from "./components/Patients.jsx";
import PatientDetail from "./components/PatientDetail.jsx";
import NewMeasurement from "./components/NewMeasurement.jsx";

// Views: dashboard | patients | patient (detail + history) | measure
export default function App() {
  const [session, setSession] = useState(getSession);
  const [view, setView] = useState({ name: "dashboard" });

  const logout = useCallback(() => {
    clearSession();
    setSession(null);
    setView({ name: "dashboard" });
  }, []);

  // Any 401 from the API ends the session
  const onAuthError = useCallback(
    (err) => {
      if (err && err.status === 401) logout();
    },
    [logout]
  );

  if (!session) {
    return <Login onLogin={(s) => { setSession(s); setView({ name: "dashboard" }); }} />;
  }

  const ctx = { token: session.token, go: setView, onAuthError };

  let content;
  switch (view.name) {
    case "patients":
      content = <Patients {...ctx} />;
      break;
    case "patient":
      content = <PatientDetail {...ctx} patientId={view.id} />;
      break;
    case "measure":
      content = <NewMeasurement {...ctx} patientId={view.id} />;
      break;
    default:
      content = <Dashboard {...ctx} user={session.user} />;
  }

  return (
    <Layout user={session.user} view={view.name} go={setView} onLogout={logout}>
      {content}
    </Layout>
  );
}

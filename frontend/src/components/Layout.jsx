const NAV = [
  { name: "dashboard", label: "Dashboard" },
  { name: "patients", label: "Patients" },
  { name: "measure", label: "New measurement" },
];

export default function Layout({ user, view, go, onLogout, children }) {
  const active = view === "patient" ? "patients" : view;
  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand">
          Limb<span>O</span><sub>2</sub>
        </div>
        <nav>
          {NAV.map((n) => (
            <button
              key={n.name}
              className={"nav-item" + (active === n.name ? " active" : "")}
              onClick={() => go({ name: n.name })}
            >
              {n.label}
            </button>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="user-name">{user.full_name}</div>
          <div className="user-role">{user.role}</div>
          <button className="btn btn-ghost" onClick={onLogout}>Log out</button>
        </div>
      </aside>
      <main className="content">{children}</main>
    </div>
  );
}

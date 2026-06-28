import { NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function Navbar() {
  const { email, logout } = useAuth();

  return (
    <div className="topbar">
      <div className="brand">
        FundDocs <span className="brand-mark">AI</span>
      </div>
      <div className="nav-tabs">
        <NavLink to="/documents" className={({ isActive }) => "nav-tab" + (isActive ? " active" : "")}>
          Documents
        </NavLink>
        <NavLink to="/chat" className={({ isActive }) => "nav-tab" + (isActive ? " active" : "")}>
          Ask
        </NavLink>
      </div>
      <div className="topbar-right">
        <span>{email}</span>
        <button className="logout-btn" onClick={logout}>Sign out</button>
      </div>
    </div>
  );
}

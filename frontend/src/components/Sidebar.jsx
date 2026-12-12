
import { NavLink } from "react-router-dom";
import {
  ShieldCheck,
  LayoutDashboard,
  FolderOpen,
  Users,
  ClipboardList
} from "lucide-react";

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon"><ShieldCheck size={24} /></div>
        <div>
          <h2>TrustVault</h2>
          <span>SECURE WORKSPACE</span>
        </div>
      </div>

      <p className="nav-label">WORKSPACE</p>

      <nav className="nav-links">
        <NavLink to="/" end>
          <LayoutDashboard size={18} /> Dashboard
        </NavLink>
        <NavLink to="/shared">
          <Users size={18} /> Shared with me
        </NavLink>
        <NavLink to="/audit">
          <ClipboardList size={18} /> Audit trail
        </NavLink>
      </nav>

      <div className="sidebar-bottom">
        <div className="security-status">
          <ShieldCheck size={18} />
          <div>
            <strong>Vault protected</strong>
            <span>Secure workspace</span>
          </div>
        </div>
        <p>TrustVault · Version 1.0</p>
      </div>
    </aside>
  );
}

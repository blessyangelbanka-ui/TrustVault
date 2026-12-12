
import { LogOut, ShieldCheck } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();

  async function handleLogout() {
    try {
      await logout();
    } catch (error) {
      console.error(error);
    }
  }

  return (
    <header className="topbar">
      <div className="topbar-title">
        <ShieldCheck size={18} />
        <span>Private document workspace</span>
      </div>

      <div className="topbar-user">
        <div className="avatar">
          {(user?.name || "U").charAt(0).toUpperCase()}
        </div>
        <div className="user-details">
          <strong>{user?.name || "User"}</strong>
          <span>{user?.email || ""}</span>
        </div>
        <button className="icon-button" onClick={handleLogout} title="Logout">
          <LogOut size={18} />
        </button>
      </div>
    </header>
  );
}

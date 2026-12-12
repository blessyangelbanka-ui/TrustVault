
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ShieldCheck } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Signup() {
  const { signup, loading } = useAuth();
  const navigate = useNavigate();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");

    try {
      await signup(name, email, password);
      navigate("/");
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="brand-icon"><ShieldCheck size={25} /></div>
        <h1>Create your vault</h1>
        <p>Set up your secure TrustVault account.</p>

        <form className="form-grid" onSubmit={handleSubmit}>
          {error && <div className="error-message">{error}</div>}

          <label>
            Full name
            <input
              value={name}
              onChange={e => setName(e.target.value)}
              placeholder="Your name"
              minLength={2}
              maxLength={100}
              required
            />
          </label>

          <label>
            Email address
            <input
              type="email"
              value={email}
              onChange={e => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
            />
          </label>

          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={e => setPassword(e.target.value)}
              placeholder="At least 12 characters"
              minLength={12}
              maxLength={128}
              required
            />
          </label>

          <button className="primary-button" disabled={loading}>
            {loading ? "Creating account..." : "Create secure account"}
          </button>
        </form>

        <div className="auth-footer">
          Already registered? <Link to="/login">Sign in</Link>
        </div>
      </div>
    </div>
  );
}

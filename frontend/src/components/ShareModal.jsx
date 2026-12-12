import { useCallback, useEffect, useState } from "react";
import { X, Share2, Users, ShieldCheck, ShieldOff } from "lucide-react";
import { apiRequest } from "../services/api";

export default function ShareModal({ document, onClose }) {
  const [email, setEmail] = useState("");
  const [accessLevel, setAccessLevel] = useState("view");
  const [shares, setShares] = useState([]);
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const loadShares = useCallback(async () => {
    try {
      setError("");
      const result = await apiRequest(
        `/documents/${document.id}/shares`
      );
      setShares(Array.isArray(result) ? result : []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [document.id]);

  useEffect(() => {
    loadShares();
  }, [loadShares]);

  async function handleShare(event) {
    event.preventDefault();

    if (!email.trim()) {
      setError("Enter the recipient's email address.");
      return;
    }

    setBusy(true);
    setError("");
    setMessage("");

    try {
      await apiRequest(`/documents/${document.id}/share`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          recipient_email: email.trim().toLowerCase(),
          access_level: accessLevel
        })
      });

      setEmail("");
      setMessage("Document shared successfully.");
      await loadShares();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleRevoke(recipientId) {
    const confirmed = window.confirm(
      "Revoke this user's access to the document?"
    );

    if (!confirmed) return;

    setBusy(true);
    setError("");
    setMessage("");

    try {
      await apiRequest(
        `/documents/${document.id}/share/${recipientId}`,
        { method: "DELETE" }
      );

      setMessage("Access revoked successfully.");
      await loadShares();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  const activeShares = shares.filter((share) => share.active);

  return (
    <div style={styles.overlay}>
      <div style={styles.modal}>
        <div style={styles.header}>
          <div>
            <h2 style={styles.heading}>
              <Share2 size={20} /> Manage document access
            </h2>
            <p style={styles.subtitle}>
              {document.original_filename}
            </p>
          </div>

          <button onClick={onClose} style={styles.closeButton}>
            <X size={22} />
          </button>
        </div>

        <form onSubmit={handleShare} style={styles.form}>
          <h3 style={styles.sectionHeading}>Share with a user</h3>

          <label style={styles.label}>Recipient email</label>
          <input
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            placeholder="Enter registered user's email"
            required
            style={styles.input}
          />

          <label style={styles.label}>Permission</label>
          <select
            value={accessLevel}
            onChange={(event) => setAccessLevel(event.target.value)}
            style={styles.input}
          >
            <option value="view">View only</option>
            <option value="download">View and download</option>
          </select>

          <button type="submit" disabled={busy} style={styles.primaryButton}>
            <Share2 size={16} />
            {busy ? "Please wait..." : "Share document"}
          </button>
        </form>

        {message && <p style={styles.success}>{message}</p>}
        {error && <p style={styles.error}>{error}</p>}

        <div style={styles.listSection}>
          <h3 style={styles.sectionHeading}>
            <Users size={18} /> Existing shared users
            <span style={styles.count}>{activeShares.length} active</span>
          </h3>

          {loading ? (
            <p>Loading shared users...</p>
          ) : shares.length === 0 ? (
            <p style={styles.empty}>This document has not been shared yet.</p>
          ) : (
            <div style={styles.shareList}>
              {shares.map((share) => (
                <div key={share.recipient_id} style={styles.shareItem}>
                  <div style={{ minWidth: 0 }}>
                    <strong style={styles.email}>
                      {share.recipient_email}
                    </strong>

                    <p style={styles.permission}>
                      Permission: {share.access_level === "download"
                        ? "View and download"
                        : "View only"}
                    </p>

                    <span
                      style={{
                        ...styles.status,
                        color: share.active ? "#15803d" : "#b91c1c"
                      }}
                    >
                      {share.active ? (
                        <><ShieldCheck size={14} /> Active</>
                      ) : (
                        <><ShieldOff size={14} /> Revoked</>
                      )}
                    </span>
                  </div>

                  {share.active && (
                    <button
                      type="button"
                      disabled={busy}
                      onClick={() => handleRevoke(share.recipient_id)}
                      style={styles.revokeButton}
                    >
                      Revoke
                    </button>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        <button onClick={onClose} style={styles.doneButton}>
          Done
        </button>
      </div>
    </div>
  );
}

const styles = {
  overlay: {
    position: "fixed",
    inset: 0,
    zIndex: 1000,
    background: "rgba(0,0,0,0.6)",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    padding: 16
  },
  modal: {
    background: "#fff",
    color: "#172033",
    width: "100%",
    maxWidth: 560,
    maxHeight: "90vh",
    overflowY: "auto",
    borderRadius: 14,
    padding: 24,
    boxShadow: "0 20px 60px rgba(0,0,0,0.25)"
  },
  header: {
    display: "flex",
    justifyContent: "space-between",
    gap: 12,
    alignItems: "flex-start",
    marginBottom: 20
  },
  heading: {
    display: "flex",
    alignItems: "center",
    gap: 9,
    fontSize: 20,
    margin: 0
  },
  subtitle: {
    color: "#64748b",
    fontSize: 13,
    marginTop: 7,
    overflowWrap: "anywhere"
  },
  closeButton: {
    border: 0,
    background: "transparent",
    cursor: "pointer"
  },
  form: {
    display: "grid",
    gap: 10,
    paddingBottom: 20,
    borderBottom: "1px solid #e2e8f0"
  },
  sectionHeading: {
    display: "flex",
    alignItems: "center",
    gap: 8,
    fontSize: 16,
    margin: "0 0 8px"
  },
  label: {
    fontSize: 13,
    fontWeight: 600
  },
  input: {
    width: "100%",
    boxSizing: "border-box",
    padding: 11,
    border: "1px solid #cbd5e1",
    borderRadius: 8,
    fontSize: 14
  },
  primaryButton: {
    display: "flex",
    justifyContent: "center",
    alignItems: "center",
    gap: 8,
    padding: 12,
    border: 0,
    borderRadius: 8,
    background: "#253b80",
    color: "#fff",
    fontWeight: 600,
    cursor: "pointer",
    marginTop: 5
  },
  success: {
    color: "#15803d",
    fontSize: 13
  },
  error: {
    color: "#b91c1c",
    fontSize: 13
  },
  listSection: {
    marginTop: 20
  },
  count: {
    marginLeft: "auto",
    fontSize: 12,
    color: "#64748b",
    fontWeight: 400
  },
  empty: {
    color: "#64748b",
    fontSize: 14
  },
  shareList: {
    display: "grid",
    gap: 10
  },
  shareItem: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: 12,
    padding: 13,
    border: "1px solid #e2e8f0",
    borderRadius: 9
  },
  email: {
    fontSize: 14,
    overflowWrap: "anywhere"
  },
  permission: {
    color: "#64748b",
    fontSize: 12,
    margin: "5px 0"
  },
  status: {
    display: "inline-flex",
    alignItems: "center",
    gap: 5,
    fontSize: 12,
    fontWeight: 600
  },
  revokeButton: {
    border: "1px solid #fecaca",
    background: "#fff1f2",
    color: "#b91c1c",
    borderRadius: 7,
    padding: "8px 11px",
    cursor: "pointer",
    fontWeight: 600
  },
  doneButton: {
    width: "100%",
    padding: 11,
    marginTop: 20,
    border: "1px solid #cbd5e1",
    background: "#f8fafc",
    borderRadius: 8,
    cursor: "pointer",
    fontWeight: 600
  }
};
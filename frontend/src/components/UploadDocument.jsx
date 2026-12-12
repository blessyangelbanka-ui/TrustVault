
import { useState } from "react";
import { UploadCloud } from "lucide-react";
import { apiRequest } from "../services/api";

export default function UploadDocument({ onUploaded }) {
  const [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function handleUpload(event) {
    event.preventDefault();

    if (!file) {
      setError("Choose a document first.");
      return;
    }

    setBusy(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("file", file);

      await apiRequest("/documents/upload", {
        method: "POST",
        body: formData
      });

      setFile(null);
      event.target.reset();
      await onUploaded();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="panel form-grid" onSubmit={handleUpload}>
      <div className="panel-heading">
        <h2>Upload a document</h2>
        <UploadCloud size={21} />
      </div>

      <label>
        Select a file (maximum 10 MB)
        <input
          type="file"
          onChange={e => setFile(e.target.files?.[0] || null)}
          required
        />
      </label>

      {file && <p className="muted">Selected: {file.name}</p>}
      {error && <div className="error-message">{error}</div>}

      <button className="primary-button" disabled={busy || !file}>
        {busy ? "Uploading..." : "Upload privately"}
      </button>
    </form>
  );
}

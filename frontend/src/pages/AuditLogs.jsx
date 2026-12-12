
import { useEffect, useState } from "react";
import { apiRequest } from "../services/api";
import AuditTimeline from "../components/AuditTimeline";

export default function AuditLogs() {
  const [documents, setDocuments] = useState([]);
  const [documentId, setDocumentId] = useState("");
  const [logs, setLogs] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest("/documents/")
      .then(result => {
        const items = Array.isArray(result) ? result : [];
        setDocuments(items);
        if (items.length) setDocumentId(items[0].id);
      })
      .catch(err => setError(err.message));
  }, []);

  useEffect(() => {
    if (!documentId) {
      setLogs([]);
      return;
    }

    apiRequest(`/audit/${documentId}`)
      .then(result => setLogs(Array.isArray(result) ? result : []))
      .catch(err => setError(err.message));
  }, [documentId]);

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>Audit trail</h1>
          <p>Review recorded activity for documents you own.</p>
        </div>
      </div>

      <section className="panel">
        <div className="form-grid">
          <label>
            Select document
            <select
              value={documentId}
              onChange={e => setDocumentId(e.target.value)}
            >
              <option value="">Choose a document</option>
              {documents.map(document => (
                <option key={document.id} value={document.id}>
                  {document.original_filename}
                </option>
              ))}
            </select>
          </label>
        </div>

        {error && <div className="error-message">{error}</div>}

        <div className="panel-heading" style={{ marginTop: 25 }}>
          <h2>Security activity</h2>
          <span className="muted">{logs.length} events</span>
        </div>

        <AuditTimeline logs={logs} />
      </section>
    </>
  );
}

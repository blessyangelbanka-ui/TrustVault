
import { useCallback, useEffect, useState } from "react";
import { FileText, Download, Eye } from "lucide-react";

import {
  API_BASE_URL,
  apiRequest,
  downloadDocument
} from "../services/api";

export default function SharedDocuments() {
  const [documents, setDocuments] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const loadDocuments = useCallback(async () => {
    try {
      setError("");

      const result = await apiRequest("/documents/shared-with-me");

      setDocuments(Array.isArray(result) ? result : []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDocuments();
  }, [loadDocuments]);

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>Shared with me</h1>
          <p>Documents other users have shared with your account.</p>
        </div>
      </div>

      <section className="panel">
        <div className="panel-heading">
          <h2>Available shared documents</h2>
          <span className="muted">
            {documents.length} files
          </span>
        </div>

        {error && <div className="error-message">{error}</div>}

        {loading ? (
          <p className="muted">Loading shared documents...</p>
        ) : documents.length === 0 ? (
          <div className="empty-state">
            <FileText size={30} />
            <p>No documents have been shared with you yet.</p>
          </div>
        ) : (
          <div className="document-grid">
            {documents.map(document => (
              <article
                className="document-card"
                key={document.id}
              >
                <div className="document-icon">
                  <FileText size={22} />
                </div>

                <h3>{document.original_filename}</h3>

                <p>
                  Permission: {document.access_level}
                </p>

                <div className="card-actions">
                  <button
                    className="secondary-button"
                    onClick={() =>
                      window.open(
                        `${API_BASE_URL}/documents/${document.id}/view`,
                        "_blank",
                        "noopener,noreferrer"
                      )
                    }
                  >
                    <Eye size={15} /> View
                  </button>

                  {document.access_level === "download" && (
                    <button
                      className="secondary-button"
                      onClick={() =>
                        downloadDocument(
                          document.id,
                          document.original_filename
                        )
                      }
                    >
                      <Download size={15} /> Download
                    </button>
                  )}
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </>
  );
}

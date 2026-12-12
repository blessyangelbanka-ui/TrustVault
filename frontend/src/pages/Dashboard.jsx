
import { useCallback, useEffect, useState } from "react";
import { FileText, ShieldCheck, Users } from "lucide-react";

import {
  API_BASE_URL,
  apiRequest,
  downloadDocument
} from "../services/api";
import UploadDocument from "../components/UploadDocument";
import DocumentCard from "../components/DocumentCard";
import ShareModal from "../components/ShareModal";

export default function Dashboard() {
  const [documents, setDocuments] = useState([]);
  const [selectedDocument, setSelectedDocument] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const loadDocuments = useCallback(async () => {
    try {
      setError("");
      const result = await apiRequest("/documents/");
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

  async function handleDownload(document) {
    try {
      await downloadDocument(document.id, document.original_filename);
    } catch (err) {
      setError(err.message);
    }
  }

  function handleView(document) {
  window.open(
    `${API_BASE_URL}/documents/${document.id}/view`,
    "_blank",
    "noopener,noreferrer"
  );
}

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>My Vault</h1>
          <p>Manage your private documents and access permissions.</p>
        </div>
      </div>

      <section className="stats-grid">
        <div className="stat-card">
          <FileText size={20} color="#a99eff" />
          <span>My documents</span>
          <h2>{documents.length}</h2>
        </div>

        <div className="stat-card">
          <ShieldCheck size={20} color="#65d6b1" />
          <span>Private storage</span>
          <h2>Protected</h2>
        </div>

        <div className="stat-card">
          <Users size={20} color="#e6bb72" />
          <span>Sharing</span>
          <h2>Controlled</h2>
        </div>
      </section>

      <UploadDocument onUploaded={loadDocuments} />

      <section className="panel">
        <div className="panel-heading">
          <h2>Your documents</h2>
          <span className="muted">{documents.length} files</span>
        </div>

        {error && <div className="error-message">{error}</div>}

        {loading ? (
          <p className="muted">Loading documents...</p>
        ) : documents.length === 0 ? (
          <div className="empty-state">
            <FileText size={30} />
            <p>Your vault is empty. Upload your first document.</p>
          </div>
        ) : (
          <div className="document-grid">
            {documents.map(document => (
              <DocumentCard
                key={document.id}
                document={document}
                onView={handleView}
                onDownload={handleDownload}
                onShare={setSelectedDocument}
              />
            ))}
          </div>
        )}
      </section>

      {selectedDocument && (
        <ShareModal
          document={selectedDocument}
          onClose={() => setSelectedDocument(null)}
        />
      )}
    </>
  );
}

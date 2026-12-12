
import { FileText, Download, Eye, Share2 } from "lucide-react";

export default function DocumentCard({
  document,
  onView,
  onDownload,
  onShare
}) {
  return (
    <article className="document-card">
      <div className="document-icon"><FileText size={22} /></div>

      <h3>{document.original_filename}</h3>

      <p>{(document.file_size / 1024).toFixed(1)} KB</p>
      <p>
        Added {new Date(document.created_at).toLocaleDateString()}
      </p>

      <div className="card-actions">
        <button className="secondary-button" onClick={() => onView(document)}>
          <Eye size={15} /> View
        </button>

        <button
          className="secondary-button"
          onClick={() => onDownload(document)}
        >
          <Download size={15} /> Download
        </button>

        <button className="secondary-button" onClick={() => onShare(document)}>
          <Share2 size={15} /> Share
        </button>
      </div>
    </article>
  );
}

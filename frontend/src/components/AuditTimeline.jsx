
export default function AuditTimeline({ logs = [] }) {
  if (!logs.length) {
    return (
      <div className="empty-state">
        No audit activity found for this document.
      </div>
    );
  }

  return (
    <div className="audit-list">
      {logs.map(log => (
        <article className="audit-entry" key={log.id}>
          <div className="audit-dot" />

          <div className="audit-content">
            <strong>{log.action.toUpperCase()}</strong>
            <p>{log.details || "Security event recorded."}</p>
            <span>{new Date(log.created_at).toLocaleString()}</span>

            <details>
              <summary>Verify entry details</summary>
              <p>Actor: {log.actor_id || "System"}</p>
              <p>Previous hash: {log.previous_hash || "Genesis entry"}</p>
              <p>Entry hash: {log.entry_hash}</p>
            </details>
          </div>
        </article>
      ))}
    </div>
  );
}

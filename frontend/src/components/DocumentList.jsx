import React from "react";

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function DocumentList({ documents, onDelete }) {
  if (!documents.length) {
    return <p className="empty-state">No documents indexed yet.</p>;
  }

  return (
    <ul className="doc-list">
      {documents.map((doc) => (
        <li key={doc.id} className={`doc-card status-${doc.status}`}>
          <button
            className="doc-remove"
            title="Remove document"
            onClick={() => onDelete(doc.id)}
          >
            ✕
          </button>
          <div className="doc-name">{doc.filename}</div>
          <div className="doc-meta">
            <span>{doc.status}</span>
            <span>{formatSize(doc.size_bytes)}</span>
            <span>{doc.chunk_count} chunks</span>
          </div>
          {doc.status === "failed" && doc.error_message && (
            <div className="doc-meta" style={{ color: "#a83232" }}>
              {doc.error_message}
            </div>
          )}
        </li>
      ))}
    </ul>
  );
}

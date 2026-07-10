import React, { useEffect, useState } from "react";
import DocumentUpload from "./components/DocumentUpload.jsx";
import DocumentList from "./components/DocumentList.jsx";
import ChatInterface from "./components/ChatInterface.jsx";
import { fetchDocuments, fetchHealth, deleteDocument } from "./api.js";

export default function App() {
  const [documents, setDocuments] = useState([]);
  const [online, setOnline] = useState(null);
  const [error, setError] = useState(null);

  async function refreshDocuments() {
    try {
      const data = await fetchDocuments();
      setDocuments(data.documents);
    } catch (err) {
      setError(`Could not load documents: ${err.message}`);
    }
  }

  useEffect(() => {
    fetchHealth()
      .then(() => setOnline(true))
      .catch(() => setOnline(false));
    refreshDocuments();
  }, []);

  async function handleDelete(id) {
    try {
      await deleteDocument(id);
      setDocuments((docs) => docs.filter((d) => d.id !== id));
    } catch (err) {
      setError(`Could not delete document: ${err.message}`);
    }
  }

  function handleUploaded(doc) {
    setDocuments((docs) => [doc, ...docs]);
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="brand">
          <h1>The Document Assistant</h1>
          <span className="tagline">Retrieval-Augmented Reading Room</span>
        </div>
        <span className={`status-pill ${online ? "online" : "offline"}`}>
          {online === null ? "checking…" : online ? "● backend online" : "● backend offline"}
        </span>
      </header>

      <div className="app-body">
        <aside className="sidebar">
          <div>
            <p className="panel-title">Upload</p>
            <DocumentUpload onUploaded={handleUploaded} onError={setError} />
          </div>
          <div>
            <p className="panel-title">Library ({documents.length})</p>
            <DocumentList documents={documents} onDelete={handleDelete} />
          </div>
        </aside>

        <main className="main-panel">
          {error && (
            <div className="error-banner" onClick={() => setError(null)}>
              {error} <em>(click to dismiss)</em>
            </div>
          )}
          <ChatInterface documents={documents} onError={setError} />
        </main>
      </div>
    </div>
  );
}

import React, { useRef, useState } from "react";
import { uploadDocument } from "../api.js";

export default function DocumentUpload({ onUploaded, onError }) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);
  const [progress, setProgress] = useState(null);
  const [busy, setBusy] = useState(false);

  async function handleFiles(fileList) {
    const files = Array.from(fileList || []);
    if (!files.length) return;
    setBusy(true);
    for (const file of files) {
      setProgress(0);
      try {
        const doc = await uploadDocument(file, setProgress);
        onUploaded(doc);
      } catch (err) {
        onError(`Upload failed for ${file.name}: ${err.message}`);
      }
    }
    setProgress(null);
    setBusy(false);
    if (inputRef.current) inputRef.current.value = "";
  }

  return (
    <div>
      <div
        className={`dropzone${dragging ? " dragging" : ""}`}
        role="button"
        tabIndex={0}
        onClick={() => inputRef.current?.click()}
        onKeyDown={(e) => e.key === "Enter" && inputRef.current?.click()}
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          handleFiles(e.dataTransfer.files);
        }}
      >
        <p>
          <strong>{busy ? "Uploading…" : "Drop a file here"}</strong>
        </p>
        <p>or click to browse — PDF, DOCX, TXT, MD</p>
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.docx,.txt,.md"
          multiple
          hidden
          onChange={(e) => handleFiles(e.target.files)}
        />
        {progress !== null && (
          <div className="upload-progress">
            <div style={{ width: `${progress}%` }} />
          </div>
        )}
      </div>
    </div>
  );
}

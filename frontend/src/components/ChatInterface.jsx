import React, { useState } from "react";
import { askQuestion } from "../api.js";

export default function ChatInterface({ documents, onError }) {
  const [question, setQuestion] = useState("");
  const [history, setHistory] = useState([]);
  const [asking, setAsking] = useState(false);

  const readyDocs = documents.filter((d) => d.status === "ready");

  async function handleSubmit(e) {
    e.preventDefault();
    const q = question.trim();
    if (!q || asking) return;
    setAsking(true);
    try {
      const result = await askQuestion(q);
      setHistory((h) => [...h, result]);
      setQuestion("");
    } catch (err) {
      onError(`Question failed: ${err.message}`);
    } finally {
      setAsking(false);
    }
  }

  return (
    <>
      <div className="chat-scroll">
        {history.length === 0 && (
          <div className="welcome">
            {readyDocs.length === 0 ? (
              <p>
                Upload a document on the left to get started — try a PDF,
                Word doc, or plain text file. Once it finishes indexing,
                ask a question about it below.
              </p>
            ) : (
              <p>
                {readyDocs.length} document{readyDocs.length === 1 ? "" : "s"}{" "}
                indexed and ready. Ask anything about their contents — for
                example: <code>What is the PTO policy?</code>
              </p>
            )}
          </div>
        )}

        {history.map((entry, i) => (
          <div className="chat-entry" key={i}>
            <p className="chat-question">{entry.question}</p>
            <div className="chat-answer">{entry.answer}</div>
            <span className={`llm-badge ${entry.llm_used ? "generated" : "retrieved"}`}>
              {entry.llm_used ? "AI-generated answer" : "Retrieved excerpts only"}
            </span>
            {entry.sources.length > 0 && (
              <div className="sources">
                {entry.sources.map((s, idx) => (
                  <div className="source-chip" key={idx}>
                    <b>[{idx + 1}] {s.filename}</b> · chunk #{s.chunk_index} ·
                    similarity {s.score}
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>

      <form className="ask-form" onSubmit={handleSubmit}>
        <textarea
          placeholder="Ask a question about your documents…"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleSubmit(e);
            }
          }}
        />
        <button type="submit" disabled={asking || !question.trim()}>
          {asking ? "Asking…" : "Ask"}
        </button>
      </form>
    </>
  );
}

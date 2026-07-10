const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
const PREFIX = "/api/v1";

async function handle(response) {
  if (!response.ok) {
    let detail = response.statusText;
    try {
      const body = await response.json();
      detail = body.detail || JSON.stringify(body);
    } catch {
      /* ignore parse errors */
    }
    throw new Error(detail);
  }
  if (response.status === 204) return null;
  return response.json();
}

export async function fetchHealth() {
  return handle(await fetch(`${API_BASE}${PREFIX}/health`));
}

export async function fetchDocuments() {
  return handle(await fetch(`${API_BASE}${PREFIX}/documents`));
}

export async function uploadDocument(file, onProgress) {
  const formData = new FormData();
  formData.append("file", file);

  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${API_BASE}${PREFIX}/documents`);
    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable && onProgress) {
        onProgress(Math.round((e.loaded / e.total) * 100));
      }
    };
    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        resolve(JSON.parse(xhr.responseText));
      } else {
        try {
          reject(new Error(JSON.parse(xhr.responseText).detail));
        } catch {
          reject(new Error(xhr.statusText));
        }
      }
    };
    xhr.onerror = () => reject(new Error("Network error during upload"));
    xhr.send(formData);
  });
}

export async function deleteDocument(id) {
  return handle(
    await fetch(`${API_BASE}${PREFIX}/documents/${id}`, { method: "DELETE" })
  );
}

export async function askQuestion(question, documentIds) {
  return handle(
    await fetch(`${API_BASE}${PREFIX}/query`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        document_ids: documentIds && documentIds.length ? documentIds : undefined,
      }),
    })
  );
}

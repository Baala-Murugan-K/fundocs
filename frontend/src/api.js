const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function request(path, { method = "GET", body, token, isForm = false } = {}) {
  const headers = {};
  if (token) headers["Authorization"] = `Bearer ${token}`;
  if (!isForm && body !== undefined) headers["Content-Type"] = "application/json";

  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: isForm ? body : body !== undefined ? JSON.stringify(body) : undefined,
  });

  let data = null;
  try {
    data = await res.json();
  } catch {
    // empty body, fine
  }

  if (!res.ok) {
    const message = data?.detail || `Request failed (${res.status})`;
    throw new ApiError(message, res.status);
  }
  return data;
}

export const api = {
  signup: (email, password) => request("/auth/signup", { method: "POST", body: { email, password } }),
  login: (email, password) => request("/auth/login", { method: "POST", body: { email, password } }),

  listDocuments: (token) => request("/documents", { token }),
  uploadDocument: (token, file) => {
    const form = new FormData();
    form.append("file", file);
    return request("/documents/upload", { method: "POST", token, body: form, isForm: true });
  },
  getFields: (token, documentId) => request(`/documents/${documentId}/fields`, { token }),

  chatQuery: (token, query, documentId) =>
    request("/chat/query", { method: "POST", token, body: { query, document_id: documentId } }),
};

export { ApiError };

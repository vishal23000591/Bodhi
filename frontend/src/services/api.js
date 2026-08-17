import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8010";

// The free-tier LLM can take 30-90s for longer generations (practice sets, concept
// extraction), so this client uses a generous timeout rather than the axios default.
const client = axios.create({ baseURL: API_BASE_URL, timeout: 120000 });

export const api = {
  uploadDocument: (file, title, language) => {
    const form = new FormData();
    form.append("file", file);
    form.append("title", title || file.name);
    form.append("language", language);
    return client
      .post("/documents/upload", form, { headers: { "Content-Type": "multipart/form-data" } })
      .then((r) => r.data);
  },

  getDocumentStatus: (documentId) => client.get(`/documents/${documentId}/status`).then((r) => r.data),

  getTopics: (documentId) => client.get(`/documents/${documentId}/topics`).then((r) => r.data),

  teach: (payload) => client.post("/tutor/teach", payload).then((r) => r.data),

  ask: (payload) => client.post("/tutor/ask", payload).then((r) => r.data),

  submitTeachback: (payload) => client.post("/diagnosis/teachback", payload).then((r) => r.data),

  generatePractice: (payload) => client.post("/practice/generate", payload).then((r) => r.data),

  answerPractice: (payload) => client.post("/practice/answer", payload).then((r) => r.data),

  getMastery: (studentId, documentId) =>
    client.get(`/mastery/${studentId}/${documentId}`).then((r) => r.data),

  getState: (studentId, documentId) =>
    client.get(`/students/${studentId}/${documentId}/state`).then((r) => r.data),
};

export default api;

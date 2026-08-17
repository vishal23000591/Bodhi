import { createContext, useContext, useEffect, useState } from "react";

const SessionContext = createContext(null);

function getOrCreateStudentId() {
  let id = localStorage.getItem("bodhi_student_id");
  if (!id) {
    id = `student_${Math.random().toString(36).slice(2, 10)}`;
    localStorage.setItem("bodhi_student_id", id);
  }
  return id;
}

export function SessionProvider({ children }) {
  const [studentId] = useState(getOrCreateStudentId);
  const [documentId, setDocumentId] = useState(() => localStorage.getItem("bodhi_document_id") || null);
  const [language, setLanguage] = useState(() => localStorage.getItem("bodhi_language") || "ta");
  const [currentConcept, setCurrentConcept] = useState(() => localStorage.getItem("bodhi_concept") || "");
  const [topics, setTopics] = useState([]);
  const [documentTitle, setDocumentTitle] = useState("");
  const [lastSetId, setLastSetId] = useState(null);

  useEffect(() => {
    if (documentId) localStorage.setItem("bodhi_document_id", documentId);
  }, [documentId]);

  useEffect(() => {
    localStorage.setItem("bodhi_language", language);
  }, [language]);

  useEffect(() => {
    if (currentConcept) localStorage.setItem("bodhi_concept", currentConcept);
  }, [currentConcept]);

  const value = {
    studentId,
    documentId,
    setDocumentId,
    language,
    setLanguage,
    currentConcept,
    setCurrentConcept,
    topics,
    setTopics,
    documentTitle,
    setDocumentTitle,
    lastSetId,
    setLastSetId,
  };

  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

export function useSession() {
  const ctx = useContext(SessionContext);
  if (!ctx) throw new Error("useSession must be used within SessionProvider");
  return ctx;
}

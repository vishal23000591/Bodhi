import { useEffect, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import Layout from "../components/Layout";
import { useSession } from "../context/SessionContext";
import api from "../services/api";

const STEPS = [
  "Document uploaded",
  "Text extracted",
  "Concepts identified",
  "Textbook evidence indexed",
  "Learning structure created",
];

export default function Processing() {
  const location = useLocation();
  const navigate = useNavigate();
  const { setDocumentId, setDocumentTitle, setTopics } = useSession();
  const [step, setStep] = useState(0);
  const [error, setError] = useState("");
  const started = useRef(false);

  useEffect(() => {
    const file = location.state?.file;
    const language = location.state?.language || "ta";
    if (!file) {
      navigate("/");
      return;
    }
    if (started.current) return;
    started.current = true;

    const tick = setInterval(() => {
      setStep((s) => (s < STEPS.length - 2 ? s + 1 : s));
    }, 900);

    api
      .uploadDocument(file, file.name, language)
      .then(async (res) => {
        clearInterval(tick);
        setStep(STEPS.length - 1);
        setDocumentId(res.document_id);
        setDocumentTitle(file.name);
        const topicsRes = await api.getTopics(res.document_id);
        setTopics(topicsRes.topics || []);
        setTimeout(() => navigate("/textbook"), 600);
      })
      .catch((err) => {
        clearInterval(tick);
        setError(err?.response?.data?.detail || "Something went wrong while processing your textbook.");
      });

    return () => clearInterval(tick);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <Layout>
      <div className="text-center space-y-6">
        <h1 className="text-2xl font-semibold text-ink">Preparing your textbook</h1>
        <div className="rounded-2xl border border-cream-dark bg-paper p-6 max-w-sm mx-auto text-left space-y-3">
          {STEPS.map((label, i) => (
            <div key={label} className="flex items-center gap-3">
              <span>{i <= step ? "✓" : "○"}</span>
              <span className={i <= step ? "text-ink" : "text-ink-soft/60"}>{label}</span>
            </div>
          ))}
        </div>
        {error ? (
          <div className="space-y-3">
            <p className="text-rust">{error}</p>
            <button onClick={() => navigate("/")} className="px-5 py-2 rounded-full bg-rust text-white">
              Try again
            </button>
          </div>
        ) : (
          <p className="text-ink-soft text-sm">Almost ready...</p>
        )}
      </div>
    </Layout>
  );
}

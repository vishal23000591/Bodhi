import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import Layout from "../components/Layout";
import TutorMessage from "../components/TutorMessage";
import { useSession } from "../context/SessionContext";
import api from "../services/api";

export default function Learn() {
  const navigate = useNavigate();
  const { studentId, documentId, language, currentConcept } = useSession();
  const [teaching, setTeaching] = useState(null);
  const [loading, setLoading] = useState(true);
  const [question, setQuestion] = useState("");
  const [askAnswer, setAskAnswer] = useState(null);
  const [asking, setAsking] = useState(false);

  useEffect(() => {
    if (!documentId || !currentConcept) {
      navigate("/textbook");
      return;
    }
    setLoading(true);
    api
      .teach({ student_id: studentId, document_id: documentId, concept: currentConcept, language })
      .then(setTeaching)
      .finally(() => setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentConcept]);

  const handleAsk = () => {
    if (!question.trim()) return;
    setAsking(true);
    setAskAnswer(null);
    api
      .ask({ student_id: studentId, document_id: documentId, concept: currentConcept, question, language })
      .then(setAskAnswer)
      .finally(() => setAsking(false));
  };

  return (
    <Layout>
      <div className="space-y-6">
        <h1 className="text-2xl font-semibold text-ink text-center">🌱 {currentConcept}</h1>

        {loading || !teaching ? (
          <p className="text-center text-ink-soft">Bodhi is preparing your lesson...</p>
        ) : (
          <TutorMessage
            action={teaching.teaching_action}
            text={teaching.explanation}
            evidencePages={teaching.evidence_pages}
            grounded={teaching.grounded}
          />
        )}

        <div className="rounded-2xl border border-cream-dark bg-paper p-5 space-y-3">
          <p className="text-sm font-medium text-ink-soft">Ask a doubt</p>
          <div className="flex gap-2">
            <input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleAsk()}
              placeholder="Why does the plant need sunlight?"
              className="flex-1 rounded-xl border border-cream-dark bg-cream px-4 py-2 outline-none focus:border-rust"
            />
            <button
              onClick={handleAsk}
              disabled={asking || !question.trim()}
              className="px-5 py-2 rounded-full bg-gold text-white font-medium disabled:opacity-40"
            >
              {asking ? "..." : "Ask"}
            </button>
          </div>
          {askAnswer && (
            <TutorMessage text={askAnswer.answer} evidencePages={askAnswer.evidence_pages} grounded={askAnswer.grounded} />
          )}
        </div>

        <div className="text-center">
          <button
            onClick={() => navigate("/teachback")}
            className="px-6 py-2.5 rounded-full bg-rust text-white font-medium hover:bg-rust-dark transition-colors"
          >
            I understand →
          </button>
        </div>
      </div>
    </Layout>
  );
}

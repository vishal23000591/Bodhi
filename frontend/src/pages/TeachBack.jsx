import { useState } from "react";
import { useNavigate } from "react-router-dom";
import Layout from "../components/Layout";
import TeachBackBox from "../components/TeachBackBox";
import DiagnosisCard from "../components/DiagnosisCard";
import { useSession } from "../context/SessionContext";
import api from "../services/api";

export default function TeachBack() {
  const navigate = useNavigate();
  const { studentId, documentId, currentConcept } = useSession();
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleSubmit = (answer) => {
    setLoading(true);
    api
      .submitTeachback({ student_id: studentId, document_id: documentId, concept: currentConcept, answer })
      .then(setResult)
      .finally(() => setLoading(false));
  };

  const nextStep = () => {
    if (!result) return;
    if (result.next_action === "RETEACH") navigate("/learn");
    else if (result.next_action === "PRACTICE") navigate("/practice");
    else navigate("/mastery");
  };

  const nextLabel =
    result?.next_action === "RETEACH" ? "Learn Again" : result?.next_action === "PRACTICE" ? "Start Practice" : "See Mastery";

  return (
    <Layout>
      <div className="space-y-6">
        {!result ? (
          <TeachBackBox concept={currentConcept} onSubmit={handleSubmit} loading={loading} />
        ) : (
          <>
            <DiagnosisCard diagnosis={result.diagnosis} mastery={result.mastery} />
            <div className="text-center">
              <button
                onClick={nextStep}
                className="px-6 py-2.5 rounded-full bg-rust text-white font-medium hover:bg-rust-dark transition-colors"
              >
                {nextLabel}
              </button>
            </div>
          </>
        )}
      </div>
    </Layout>
  );
}

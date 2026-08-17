import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import Layout from "../components/Layout";
import MasteryChart from "../components/MasteryChart";
import { useSession } from "../context/SessionContext";
import api from "../services/api";

const ACTION_COPY = {
  CONTINUE_CURRENT: "Keep working on this concept.",
  REPAIR_PREREQUISITE: "Let's strengthen a prerequisite concept first.",
  NEXT_CONCEPT: "Great! Ready for the next concept.",
  COMPLETE: "You've completed this textbook's concepts.",
};

export default function Mastery() {
  const navigate = useNavigate();
  const { studentId, documentId, currentConcept, setCurrentConcept } = useSession();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!documentId) {
      navigate("/");
      return;
    }
    api
      .getMastery(studentId, documentId)
      .then(setData)
      .finally(() => setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const goNext = () => {
    const rec = data?.recommendation;
    if (!rec || rec.action === "COMPLETE") {
      navigate("/textbook");
      return;
    }
    if (rec.next_concept) setCurrentConcept(rec.next_concept);
    navigate(rec.action === "CONTINUE_CURRENT" ? "/learn" : "/learn");
  };

  return (
    <Layout>
      <div className="space-y-6">
        <h1 className="text-2xl font-semibold text-ink text-center">Your Mastery</h1>

        {loading || !data ? (
          <p className="text-center text-ink-soft">Loading...</p>
        ) : (
          <>
            <MasteryChart
              concept={currentConcept}
              mastery={data.mastery}
              subScores={Object.fromEntries(Object.entries(data.concept_mastery || {}).map(([k, v]) => [k, v.mastery]))}
            />

            {data.weak_concepts?.length > 0 && (
              <div className="rounded-2xl border border-cream-dark bg-paper p-5">
                <p className="font-semibold text-ink mb-2">Weak areas</p>
                <div className="flex flex-wrap gap-2">
                  {data.weak_concepts.map((w) => (
                    <span key={w} className="text-xs bg-gold/15 text-gold-dark px-3 py-1 rounded-full">
                      {w}
                    </span>
                  ))}
                </div>
              </div>
            )}

            <div className="rounded-2xl border border-cream-dark bg-paper p-5 text-center space-y-2">
              <p className="text-ink-soft text-sm">{ACTION_COPY[data.recommendation?.action] || ""}</p>
              {data.recommendation?.next_concept && (
                <p className="font-medium text-ink">Next concept: {data.recommendation.next_concept}</p>
              )}
            </div>

            <div className="text-center">
              <button
                onClick={goNext}
                className="px-6 py-2.5 rounded-full bg-rust text-white font-medium hover:bg-rust-dark transition-colors"
              >
                Continue Learning
              </button>
            </div>
          </>
        )}
      </div>
    </Layout>
  );
}

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import Layout from "../components/Layout";
import TopicCard from "../components/TopicCard";
import { useSession } from "../context/SessionContext";
import api from "../services/api";

export default function Textbook() {
  const navigate = useNavigate();
  const { documentId, documentTitle, topics, setTopics, setCurrentConcept } = useSession();
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(topics.length === 0);

  useEffect(() => {
    if (!documentId) {
      navigate("/");
      return;
    }
    if (topics.length === 0) {
      api
        .getTopics(documentId)
        .then((res) => setTopics(res.topics || []))
        .finally(() => setLoading(false));
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [documentId]);

  const startLearning = () => {
    const concept = selected || topics[0]?.name;
    if (!concept) return;
    setCurrentConcept(concept);
    navigate("/learn");
  };

  return (
    <Layout>
      <div className="space-y-6">
        <div className="text-center">
          <h1 className="text-2xl font-semibold text-ink">Your Textbook</h1>
          <p className="text-ink-soft">{documentTitle}</p>
        </div>

        {loading ? (
          <p className="text-center text-ink-soft">Loading topics...</p>
        ) : (
          <>
            <div className="grid gap-2 max-w-md mx-auto">
              {topics.map((t, i) => (
                <TopicCard
                  key={t.name}
                  topic={t}
                  index={i}
                  active={selected === t.name}
                  onClick={() => setSelected(t.name)}
                />
              ))}
            </div>
            <div className="text-center">
              <button
                onClick={startLearning}
                disabled={!selected && topics.length === 0}
                className="px-6 py-2.5 rounded-full bg-rust text-white font-medium hover:bg-rust-dark transition-colors disabled:opacity-40"
              >
                Start Learning
              </button>
            </div>
          </>
        )}
      </div>
    </Layout>
  );
}

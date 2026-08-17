import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import Layout from "../components/Layout";
import { MCQQuestion, ShortAnswerQuestion } from "../components/QuizQuestion";
import { useSession } from "../context/SessionContext";
import api from "../services/api";

export default function Practice() {
  const navigate = useNavigate();
  const { studentId, documentId, currentConcept } = useSession();
  const [loading, setLoading] = useState(true);
  const [set, setSet] = useState(null);
  const [results, setResults] = useState({});
  const [complete, setComplete] = useState(false);
  const [nextAction, setNextAction] = useState(null);

  useEffect(() => {
    if (!documentId || !currentConcept) {
      navigate("/textbook");
      return;
    }
    api
      .generatePractice({ student_id: studentId, document_id: documentId, concept: currentConcept })
      .then(setSet)
      .finally(() => setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const questions = set ? [...set.mcqs.map((q) => ({ ...q, type: "mcq" })), ...set.short_answers.map((q) => ({ ...q, type: "sa" }))] : [];
  const total = questions.length;

  const handleAnswer = (questionId, answer) => {
    api
      .answerPractice({ student_id: studentId, document_id: documentId, set_id: set.set_id, question_id: questionId, answer: String(answer) })
      .then((res) => {
        setResults((prev) => ({ ...prev, [questionId]: res }));
        if (res.set_complete) {
          setComplete(true);
          setNextAction(res.next_action);
        }
      });
  };

  return (
    <Layout wide>
      <div className="space-y-6">
        <h1 className="text-2xl font-semibold text-ink text-center">Practice Round</h1>

        {loading ? (
          <p className="text-center text-ink-soft">Generating your practice set...</p>
        ) : (
          <div className="space-y-5 max-w-xl mx-auto">
            {questions.map((q, i) =>
              q.type === "mcq" ? (
                <MCQQuestion
                  key={q.question_id}
                  index={i + 1}
                  total={total}
                  question={q}
                  result={results[q.question_id]}
                  onSubmit={(idx) => handleAnswer(q.question_id, idx)}
                />
              ) : (
                <ShortAnswerQuestion
                  key={q.question_id}
                  index={i + 1}
                  total={total}
                  question={q}
                  result={results[q.question_id]}
                  onSubmit={(text) => handleAnswer(q.question_id, text)}
                />
              )
            )}

            {complete && (
              <div className="text-center pt-2">
                <button
                  onClick={() => navigate("/mastery")}
                  className="px-6 py-2.5 rounded-full bg-rust text-white font-medium hover:bg-rust-dark transition-colors"
                >
                  {nextAction === "RETEACH" ? "Review & Continue" : "See My Mastery"}
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </Layout>
  );
}

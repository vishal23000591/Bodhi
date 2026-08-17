import EvidenceCard from "./EvidenceCard";

const ACTION_LABELS = {
  EXPLAIN: "Explanation",
  ANALOGY: "Analogy",
  EXAMPLE: "Example",
  RECAP: "Recap",
  HINT: "Hint",
  CHALLENGE: "Challenge",
  REFUSE: "Not covered",
};

export default function TutorMessage({ action, text, evidencePages, grounded = true }) {
  return (
    <div className={`rounded-2xl border p-5 ${grounded ? "border-cream-dark bg-paper" : "border-gold bg-gold/10"}`}>
      {action && (
        <span className="inline-block text-xs font-semibold uppercase tracking-wide text-rust mb-2">
          {ACTION_LABELS[action] || action}
        </span>
      )}
      <p className="text-ink leading-relaxed whitespace-pre-wrap">{text}</p>
      {grounded && <EvidenceCard pages={evidencePages} />}
    </div>
  );
}

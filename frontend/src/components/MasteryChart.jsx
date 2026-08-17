export default function MasteryChart({ concept, mastery, subScores = {} }) {
  const entries = Object.entries(subScores);
  return (
    <div className="rounded-2xl border border-cream-dark bg-paper p-6 space-y-4">
      <div>
        <div className="flex justify-between mb-1">
          <span className="font-semibold text-ink">{concept}</span>
          <span className="font-semibold text-rust">{Math.round(mastery * 100)}%</span>
        </div>
        <div className="h-3 rounded-full bg-cream-dark overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-gold to-rust rounded-full transition-all"
            style={{ width: `${Math.max(4, mastery * 100)}%` }}
          />
        </div>
      </div>

      {entries.map(([name, score]) => (
        <div key={name}>
          <div className="flex justify-between text-sm mb-1">
            <span className="text-ink-soft">{name}</span>
            <span className="text-ink-soft">{Math.round(score * 100)}%</span>
          </div>
          <div className="h-2 rounded-full bg-cream-dark overflow-hidden">
            <div className="h-full bg-leaf rounded-full" style={{ width: `${Math.max(4, score * 100)}%` }} />
          </div>
        </div>
      ))}
    </div>
  );
}

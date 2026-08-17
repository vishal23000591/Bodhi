export default function DiagnosisCard({ diagnosis, mastery }) {
  return (
    <div className="rounded-2xl border border-cream-dark bg-paper p-6 space-y-5">
      <div className="text-center">
        <p className="text-sm text-ink-soft mb-1">Your understanding</p>
        <p className="text-4xl font-bold text-rust">{Math.round(mastery * 100)}%</p>
      </div>

      {diagnosis.understood?.length > 0 && (
        <div>
          <p className="font-semibold text-leaf-dark mb-1">✓ You understood</p>
          <ul className="list-disc list-inside text-ink-soft text-sm space-y-0.5">
            {diagnosis.understood.map((u, i) => (
              <li key={i}>{u}</li>
            ))}
          </ul>
        </div>
      )}

      {diagnosis.partial?.length > 0 && (
        <div>
          <p className="font-semibold text-gold-dark mb-1">△ Partially understood</p>
          <ul className="list-disc list-inside text-ink-soft text-sm space-y-0.5">
            {diagnosis.partial.map((u, i) => (
              <li key={i}>{u}</li>
            ))}
          </ul>
        </div>
      )}

      {diagnosis.misconceptions?.length > 0 && (
        <div>
          <p className="font-semibold text-rust-dark mb-1">⚠ Misconception</p>
          <ul className="space-y-2">
            {diagnosis.misconceptions.map((m, i) => (
              <li key={i} className="text-sm bg-rust/5 rounded-lg px-3 py-2 text-ink">
                You said: <span className="italic">{m.belief}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {diagnosis.feedback && (
        <div className="rounded-xl bg-gold/10 px-4 py-3 text-sm text-ink">💡 {diagnosis.feedback}</div>
      )}
    </div>
  );
}

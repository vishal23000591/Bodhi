import { useState } from "react";

export default function TeachBackBox({ concept, onSubmit, loading }) {
  const [answer, setAnswer] = useState("");

  return (
    <div className="rounded-2xl border border-cream-dark bg-paper p-6">
      <p className="text-lg font-semibold text-ink mb-1">🧠 Your turn</p>
      <p className="text-ink-soft mb-4">Explain {concept} in your own words. Don't worry about textbook language.</p>
      <textarea
        value={answer}
        onChange={(e) => setAnswer(e.target.value)}
        rows={5}
        placeholder="Plants use sunlight..."
        className="w-full rounded-xl border border-cream-dark bg-cream px-4 py-3 text-ink outline-none focus:border-rust"
      />
      <button
        disabled={!answer.trim() || loading}
        onClick={() => onSubmit(answer)}
        className="mt-4 px-5 py-2.5 rounded-full bg-rust text-white font-medium disabled:opacity-40 hover:bg-rust-dark transition-colors"
      >
        {loading ? "Checking..." : "Check My Understanding"}
      </button>
    </div>
  );
}

import { useState } from "react";

export function MCQQuestion({ index, total, question, onSubmit, result }) {
  const [selected, setSelected] = useState(null);

  return (
    <div className="rounded-2xl border border-cream-dark bg-paper p-6">
      <p className="text-xs text-ink-soft mb-2">
        Question {index} / {total}
      </p>
      <p className="text-lg text-ink mb-4">{question.question}</p>
      <div className="space-y-2">
        {question.options.map((opt, i) => {
          const isSelected = selected === i;
          const isCorrect = result && i === selected && result.correct;
          const isWrong = result && i === selected && !result.correct;
          return (
            <button
              key={i}
              disabled={!!result}
              onClick={() => setSelected(i)}
              className={`w-full text-left rounded-xl border px-4 py-2.5 transition-colors ${
                isCorrect
                  ? "border-leaf bg-leaf/10"
                  : isWrong
                  ? "border-rust bg-rust/10"
                  : isSelected
                  ? "border-gold bg-gold/10"
                  : "border-cream-dark hover:border-gold"
              }`}
            >
              {opt}
            </button>
          );
        })}
      </div>

      {!result && (
        <button
          disabled={selected === null}
          onClick={() => onSubmit(selected)}
          className="mt-4 px-5 py-2 rounded-full bg-rust text-white font-medium disabled:opacity-40 hover:bg-rust-dark transition-colors"
        >
          Submit
        </button>
      )}

      {result && (
        <div className={`mt-4 rounded-xl px-4 py-3 text-sm ${result.correct ? "bg-leaf/10 text-leaf-dark" : "bg-rust/10 text-rust-dark"}`}>
          {result.correct ? "✅ Correct! " : "❌ Not quite. "}
          {result.feedback}
        </div>
      )}
    </div>
  );
}

export function ShortAnswerQuestion({ index, total, question, onSubmit, result }) {
  const [answer, setAnswer] = useState("");

  return (
    <div className="rounded-2xl border border-cream-dark bg-paper p-6">
      <p className="text-xs text-ink-soft mb-2">
        Short Answer {index} / {total} · {question.level}
      </p>
      <p className="text-lg text-ink mb-4">{question.question}</p>
      <textarea
        value={answer}
        onChange={(e) => setAnswer(e.target.value)}
        rows={3}
        disabled={!!result}
        className="w-full rounded-xl border border-cream-dark bg-cream px-4 py-3 text-ink outline-none focus:border-rust disabled:opacity-70"
      />
      {!result && (
        <button
          disabled={!answer.trim()}
          onClick={() => onSubmit(answer)}
          className="mt-4 px-5 py-2 rounded-full bg-rust text-white font-medium disabled:opacity-40 hover:bg-rust-dark transition-colors"
        >
          Submit
        </button>
      )}
      {result && (
        <div className={`mt-4 rounded-xl px-4 py-3 text-sm ${result.correct ? "bg-leaf/10 text-leaf-dark" : "bg-gold/10 text-gold-dark"}`}>
          {result.feedback}
        </div>
      )}
    </div>
  );
}

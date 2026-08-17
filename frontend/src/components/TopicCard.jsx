const ICONS = ["🌱", "☀️", "🧬", "💧", "🍃", "🔬", "📘", "⚡"];

export default function TopicCard({ topic, index, active, onClick }) {
  return (
    <button
      onClick={onClick}
      className={`w-full flex items-center gap-3 rounded-xl border px-4 py-3 text-left transition-colors ${
        active ? "border-rust bg-rust/5" : "border-cream-dark bg-paper hover:border-gold"
      }`}
    >
      <span className="text-xl">{ICONS[index % ICONS.length]}</span>
      <div className="flex-1">
        <p className="font-medium text-ink">{topic.name}</p>
        {topic.page && <p className="text-xs text-ink-soft">Page {topic.page}</p>}
      </div>
      {topic.prerequisites?.length > 0 && (
        <span className="text-xs text-ink-soft/70">needs {topic.prerequisites.join(", ")}</span>
      )}
    </button>
  );
}

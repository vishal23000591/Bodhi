export default function EvidenceCard({ pages }) {
  if (!pages || pages.length === 0) return null;
  return (
    <div className="mt-3 flex items-center gap-2 text-xs text-leaf-dark bg-leaf/10 rounded-lg px-3 py-2 w-fit">
      <span>📖</span>
      <span>
        Textbook evidence — Page{pages.length > 1 ? "s" : ""} {pages.join(", ")}
      </span>
    </div>
  );
}

import { useRef, useState } from "react";

const LANGUAGES = [
  { code: "ta", label: "தமிழ் (Tamil)" },
  { code: "hi", label: "हिन्दी (Hindi)" },
  { code: "te", label: "తెలుగు (Telugu)" },
  { code: "kn", label: "ಕನ್ನಡ (Kannada)" },
  { code: "ml", label: "മലയാളം (Malayalam)" },
  { code: "en", label: "English" },
];

export default function UploadBox({ language, onLanguageChange, onFileChosen }) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  const handleFiles = (files) => {
    if (files && files[0]) onFileChosen(files[0]);
  };

  return (
    <div className="space-y-4">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          handleFiles(e.dataTransfer.files);
        }}
        className={`rounded-2xl border-2 border-dashed p-10 text-center transition-colors ${
          dragging ? "border-rust bg-rust/5" : "border-cream-dark bg-paper"
        }`}
      >
        <p className="text-4xl mb-3">📚</p>
        <p className="text-ink-soft mb-5">Drag &amp; drop your textbook here</p>
        <div className="flex items-center justify-center gap-3 flex-wrap">
          <button
            onClick={() => inputRef.current?.click()}
            className="px-5 py-2.5 rounded-full bg-rust text-white font-medium hover:bg-rust-dark transition-colors"
          >
            📄 Upload PDF
          </button>
          <button
            onClick={() => inputRef.current?.click()}
            className="px-5 py-2.5 rounded-full bg-gold text-white font-medium hover:bg-gold-dark transition-colors"
          >
            📷 Upload Image
          </button>
        </div>
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.png,.jpg,.jpeg,.webp,.txt"
          className="hidden"
          onChange={(e) => handleFiles(e.target.files)}
        />
      </div>

      <div className="flex items-center justify-center gap-2">
        <label className="text-ink-soft text-sm">Language:</label>
        <select
          value={language}
          onChange={(e) => onLanguageChange(e.target.value)}
          className="rounded-lg border border-cream-dark bg-paper px-3 py-1.5 text-sm"
        >
          {LANGUAGES.map((l) => (
            <option key={l.code} value={l.code}>
              {l.label}
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}

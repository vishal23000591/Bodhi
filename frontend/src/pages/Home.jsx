import { useNavigate } from "react-router-dom";
import { useState } from "react";
import Layout from "../components/Layout";
import UploadBox from "../components/UploadBox";
import { useSession } from "../context/SessionContext";
import logo from "../assets/logo.png";

export default function Home() {
  const navigate = useNavigate();
  const { language, setLanguage } = useSession();
  const [error, setError] = useState("");

  const handleFile = (file) => {
    const maxBytes = 25 * 1024 * 1024;
    if (file.size > maxBytes) {
      setError("File is too large. Please upload something under 25MB.");
      return;
    }
    setError("");
    navigate("/processing", { state: { file, language } });
  };

  return (
    <Layout>
      <div className="text-center space-y-6">
        <img src={logo} alt="Bodhi" className="h-28 w-28 mx-auto rounded-full object-cover" />
        <div>
          <h1 className="text-3xl font-semibold text-ink">Learn from YOUR textbook</h1>
          <p className="text-ink-soft mt-1">Upload a chapter and Bodhi will teach it to you in your language.</p>
        </div>
        <UploadBox language={language} onLanguageChange={setLanguage} onFileChosen={handleFile} />
        {error && <p className="text-rust text-sm">{error}</p>}
      </div>
    </Layout>
  );
}

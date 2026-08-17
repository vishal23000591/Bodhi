import { Link } from "react-router-dom";
import logo from "../assets/logo.png";

export default function Layout({ children, wide = false }) {
  return (
    <div className="min-h-svh flex flex-col bg-cream">
      <header className="border-b border-cream-dark/80 bg-paper/70 backdrop-blur sticky top-0 z-10">
        <div className="max-w-5xl mx-auto flex items-center gap-3 px-5 py-3">
          <Link to="/" className="flex items-center gap-3">
            <img src={logo} alt="Bodhi logo" className="h-10 w-10 rounded-full object-cover" />
            <span className="text-xl font-semibold tracking-tight text-rust-dark">Bodhi</span>
          </Link>
        </div>
      </header>
      <main className={`flex-1 w-full ${wide ? "max-w-5xl" : "max-w-2xl"} mx-auto px-5 py-8`}>{children}</main>
      <footer className="text-center text-xs text-ink-soft/70 py-6">
        Your book. Your language. Your understanding.
      </footer>
    </div>
  );
}

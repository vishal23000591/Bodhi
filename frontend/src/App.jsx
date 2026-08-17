import { BrowserRouter, Routes, Route } from "react-router-dom";
import { SessionProvider } from "./context/SessionContext";
import Home from "./pages/Home";
import Processing from "./pages/Processing";
import Textbook from "./pages/Textbook";
import Learn from "./pages/Learn";
import TeachBack from "./pages/TeachBack";
import Practice from "./pages/Practice";
import Mastery from "./pages/Mastery";

export default function App() {
  return (
    <SessionProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/processing" element={<Processing />} />
          <Route path="/textbook" element={<Textbook />} />
          <Route path="/learn" element={<Learn />} />
          <Route path="/teachback" element={<TeachBack />} />
          <Route path="/practice" element={<Practice />} />
          <Route path="/mastery" element={<Mastery />} />
        </Routes>
      </BrowserRouter>
    </SessionProvider>
  );
}

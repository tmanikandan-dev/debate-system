/**
 * App.js
 * ------
 * Root component. Manages global state:
 *   - The current question.
 *   - The debate results from the API.
 *   - Loading + error states.
 *   - Dark / light theme toggle (persisted to localStorage).
 *
 * It wires together QuestionInput, LoadingSpinner, DebateViewer, and
 * FinalResult.
 *
 * API base URL is configurable via REACT_APP_API_URL; in development the
 * package.json "proxy" forwards /debate to http://localhost:8000.
 */
import React, { useEffect, useState } from "react";
import axios from "axios";

import QuestionInput from "./components/QuestionInput";
import DebateViewer from "./components/DebateViewer";
import FinalResult from "./components/FinalResult";
import LoadingSpinner from "./components/LoadingSpinner";
import "./App.css";

// Use an env var if provided, otherwise rely on the dev proxy / same origin.
const API_BASE = process.env.REACT_APP_API_URL || "";

function App() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // ----- Theme handling (dark / light) -----
  const [theme, setTheme] = useState(
    () => localStorage.getItem("debate-theme") || "light"
  );

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("debate-theme", theme);
  }, [theme]);

  const toggleTheme = () =>
    setTheme((t) => (t === "light" ? "dark" : "light"));

  // ----- Submit a question to the backend -----
  const handleSubmit = async (q) => {
    setQuestion(q);
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const res = await axios.post(
        `${API_BASE}/debate`,
        { question: q },
        { timeout: 120000 } // debates can take a while (4 LLM calls)
      );
      setResult(res.data);
    } catch (err) {
      // Friendly error messages for common cases.
      if (err.response && err.response.status === 429) {
        setError("Rate limit reached. Please wait a moment and try again.");
      } else if (err.response && err.response.data) {
        setError(
          typeof err.response.data.detail === "string"
            ? err.response.data.detail
            : "The server returned an error."
        );
      } else {
        setError(
          "Could not reach the debate server. Is the backend running on port 8000?"
        );
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <div className="brand">
          <h1>🤖 AI Debate System</h1>
          <p className="tagline">
            Four agents debate your question before answering.
          </p>
        </div>
        <button
          className="theme-toggle"
          onClick={toggleTheme}
          aria-label="Toggle theme"
          type="button"
        >
          {theme === "light" ? "🌙" : "☀️"}
        </button>
      </header>

      <main className="app-main">
        <QuestionInput onSubmit={handleSubmit} loading={loading} />

        {error && <div className="error-banner">⚠️ {error}</div>}

        {loading && <LoadingSpinner />}

        {!loading && result && (
          <>
            <div className="current-question">
              <span className="q-label">Question</span>
              <p>{result.question || question}</p>
            </div>
            <DebateViewer debateResults={result.debate_results} />
            <FinalResult
              verdict={result.final_verdict}
              question={result.question || question}
            />
          </>
        )}
      </main>

      <footer className="app-footer">
        Built with LangGraph · FastAPI · React — Agents League Hackathon
      </footer>
    </div>
  );
}

export default App;

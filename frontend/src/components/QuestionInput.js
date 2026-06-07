/**
 * QuestionInput.js
 * ----------------
 * The input form where the user types (or picks) a question to debate.
 *
 * Props:
 *   - onSubmit(question): called when the user submits.
 *   - loading: disables the form while a debate is running.
 */
import React, { useState } from "react";

// Pre-filled example questions from the project spec.
const EXAMPLES = [
  "Should I learn Python or JavaScript in 2026?",
  "Is remote work better than office work?",
  "Should I invest in cryptocurrency?",
];

function QuestionInput({ onSubmit, loading }) {
  const [value, setValue] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    const trimmed = value.trim();
    if (trimmed.length < 3 || loading) return;
    onSubmit(trimmed);
  };

  const handleExample = (q) => {
    setValue(q);
    if (!loading) onSubmit(q);
  };

  return (
    <section className="question-input" aria-label="Ask a question">
      <form onSubmit={handleSubmit} className="question-form">
        <textarea
          className="question-textarea"
          placeholder="Ask a question for the agents to debate..."
          value={value}
          onChange={(e) => setValue(e.target.value)}
          rows={3}
          disabled={loading}
          aria-label="Debate question"
        />
        <button
          type="submit"
          className="submit-btn"
          disabled={loading || value.trim().length < 3}
        >
          {loading ? "Debating..." : "Start Debate"}
        </button>
      </form>

      <div className="examples">
        <span className="examples-label">Try an example:</span>
        <div className="example-buttons">
          {EXAMPLES.map((q) => (
            <button
              key={q}
              className="example-btn"
              onClick={() => handleExample(q)}
              disabled={loading}
              type="button"
            >
              {q}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}

export default QuestionInput;

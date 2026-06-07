/**
 * FinalResult.js
 * --------------
 * Displays the Judge's final verdict:
 *   - Conclusion text
 *   - A circular confidence-score gauge (0-100)
 *   - List of contradictions found
 *   - Step-by-step reasoning chain
 *   - A "Copy result" button that copies a formatted summary to clipboard.
 */
import React, { useState } from "react";

function FinalResult({ verdict, question }) {
  const [copied, setCopied] = useState(false);

  if (!verdict) return null;

  const { conclusion, confidence_score, contradictions, reasoning_chain } =
    verdict;

  // Choose a color for the confidence gauge based on the score.
  const gaugeColor =
    confidence_score >= 70
      ? "var(--optimist)"
      : confidence_score >= 40
      ? "#e0a800"
      : "var(--critic)";

  // Build the conic-gradient for the circular gauge.
  const gaugeStyle = {
    background: `conic-gradient(${gaugeColor} ${confidence_score * 3.6}deg, var(--border) 0deg)`,
  };

  // Copy a clean text summary of the whole verdict.
  const handleCopy = async () => {
    const text =
      `Question: ${question}\n\n` +
      `Conclusion: ${conclusion}\n\n` +
      `Confidence: ${confidence_score}/100\n\n` +
      `Contradictions:\n` +
      (contradictions && contradictions.length
        ? contradictions.map((c, i) => `  ${i + 1}. ${c}`).join("\n")
        : "  None") +
      `\n\nReasoning:\n${reasoning_chain}`;

    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Clipboard API may be unavailable (e.g. non-HTTPS); ignore silently.
      setCopied(false);
    }
  };

  return (
    <section className="final-result" aria-label="Final verdict">
      <div className="final-header">
        <h2 className="section-title">⚖️ Final Verdict</h2>
        <button className="copy-btn" onClick={handleCopy} type="button">
          {copied ? "✓ Copied" : "Copy result"}
        </button>
      </div>

      <div className="verdict-top">
        {/* Circular confidence gauge */}
        <div className="confidence-gauge" style={gaugeStyle}>
          <div className="confidence-inner">
            <span className="confidence-value">{confidence_score}</span>
            <span className="confidence-label">confidence</span>
          </div>
        </div>

        {/* Conclusion text */}
        <div className="conclusion">
          <h3>Conclusion</h3>
          <p>{conclusion}</p>
        </div>
      </div>

      {/* Contradictions */}
      <div className="verdict-block">
        <h3>🔀 Contradictions Found</h3>
        {contradictions && contradictions.length > 0 ? (
          <ul className="contradiction-list">
            {contradictions.map((c, i) => (
              <li key={i}>{c}</li>
            ))}
          </ul>
        ) : (
          <p className="muted">No major contradictions detected.</p>
        )}
      </div>

      {/* Reasoning chain */}
      <div className="verdict-block">
        <h3>🧠 Reasoning Chain</h3>
        <p className="reasoning">{reasoning_chain}</p>
      </div>
    </section>
  );
}

export default FinalResult;

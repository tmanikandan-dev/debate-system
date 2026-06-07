/**
 * LoadingSpinner.js
 * -----------------
 * A simple animated spinner shown while the debate is running.
 * Accepts an optional `label` prop for contextual messaging.
 */
import React from "react";

function LoadingSpinner({ label = "Agents are debating..." }) {
  return (
    <div className="spinner-wrap" role="status" aria-live="polite">
      <div className="spinner" />
      <p className="spinner-label">{label}</p>
      {/* Animated dots that hint at the sequential agent pipeline */}
      <div className="spinner-steps">
        <span>Optimist</span>
        <span>→</span>
        <span>Critic</span>
        <span>→</span>
        <span>Fact-Checker</span>
        <span>→</span>
        <span>Judge</span>
      </div>
    </div>
  );
}

export default LoadingSpinner;

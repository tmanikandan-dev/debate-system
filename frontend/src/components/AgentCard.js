/**
 * AgentCard.js
 * ------------
 * Displays a single agent's response inside an expandable / collapsible card.
 *
 * Features:
 *   - Per-agent color + icon.
 *   - Typing animation: the response text reveals character by character.
 *   - Click the header to expand/collapse.
 *   - Shows an error badge if the agent failed.
 */
import React, { useEffect, useState } from "react";

// Maps each agent name to a CSS color variable + an emoji icon.
const AGENT_META = {
  Optimist: { color: "var(--optimist)", icon: "😊", tag: "optimist" },
  Critic: { color: "var(--critic)", icon: "🧐", tag: "critic" },
  "Fact-Checker": { color: "var(--fact)", icon: "🔍", tag: "fact" },
  Judge: { color: "var(--judge)", icon: "⚖️", tag: "judge" },
};

function AgentCard({ agent, index, animate = true }) {
  const meta = AGENT_META[agent.agent_name] || {
    color: "var(--accent)",
    icon: "🤖",
    tag: "default",
  };

  // Card open/closed state (open by default).
  const [open, setOpen] = useState(true);

  // Typing animation state.
  const [displayed, setDisplayed] = useState(animate ? "" : agent.response);

  useEffect(() => {
    if (!animate) {
      setDisplayed(agent.response);
      return;
    }
    // Reveal the text progressively. Speed scales so long responses
    // don't take forever.
    const full = agent.response || "";
    const total = full.length;
    const duration = 1200; // ms target for full reveal
    const step = Math.max(1, Math.ceil(total / (duration / 16)));
    let i = 0;

    const timer = setInterval(() => {
      i += step;
      setDisplayed(full.slice(0, i));
      if (i >= total) clearInterval(timer);
    }, 16);

    return () => clearInterval(timer);
  }, [agent.response, animate]);

  // Format a timestamp nicely (HH:MM:SS).
  const time = agent.timestamp
    ? new Date(agent.timestamp).toLocaleTimeString()
    : "";

  return (
    <article
      className={`agent-card agent-${meta.tag}`}
      style={{ "--agent-color": meta.color }}
    >
      <header
        className="agent-card-header"
        onClick={() => setOpen((o) => !o)}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === " ") setOpen((o) => !o);
        }}
      >
        <span className="agent-icon" aria-hidden="true">
          {meta.icon}
        </span>
        <span className="agent-name">
          {index + 1}. {agent.agent_name}
        </span>
        {agent.error && <span className="agent-error-badge">error</span>}
        <span className="agent-time">{time}</span>
        <span className="agent-toggle">{open ? "▾" : "▸"}</span>
      </header>

      {open && (
        <div className="agent-card-body">
          {/* Preserve line breaks from the LLM response */}
          <p className="agent-response">{displayed}</p>
        </div>
      )}
    </article>
  );
}

export default AgentCard;

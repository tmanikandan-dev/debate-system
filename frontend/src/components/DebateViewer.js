/**
 * DebateViewer.js
 * ---------------
 * Renders the list of agent responses sequentially as a series of
 * AgentCard components. Each card animates its text independently,
 * producing the effect of agents "speaking" one after another.
 */
import React from "react";
import AgentCard from "./AgentCard";

function DebateViewer({ debateResults }) {
  if (!debateResults || debateResults.length === 0) return null;

  return (
    <section className="debate-viewer" aria-label="Agent debate">
      <h2 className="section-title">🗣️ The Debate</h2>
      <div className="debate-cards">
        {debateResults.map((agent, idx) => (
          <AgentCard
            key={`${agent.agent_name}-${idx}`}
            agent={agent}
            index={idx}
            animate={true}
          />
        ))}
      </div>
    </section>
  );
}

export default DebateViewer;

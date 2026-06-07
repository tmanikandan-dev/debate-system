# 🤖 Multi-Agent Research Debate System

> Built for the **Agents League Hackathon — Creative Apps track**

A system where **four AI agents take different viewpoints and debate a topic**
before producing a final answer. Instead of a single AI giving one answer,
this creates *structured reasoning conflict* before output.

```
User asks a question  →  4 agents debate  →  Final judge gives conclusion
```

## 🧠 The Four Agents

| Agent | Role |
|-------|------|
| 😊 **Optimist** | Argues the positive side — opportunities, benefits |
| 🧐 **Critic** | Argues the negative side — risks, drawbacks, rebuttals |
| 🔍 **Fact-Checker** | Verifies claims, adds data, cites source types |
| ⚖️ **Judge** | Reviews all arguments, resolves contradictions, gives the final verdict |

The agents run **sequentially** via a LangGraph `StateGraph`:

```
START → Optimist → Critic → Fact-Checker → Judge → END
```

Each agent receives the previous agents' responses as context.

## 🏗️ Tech Stack

- **Multi-agent orchestration**: LangGraph (`StateGraph`)
- **LLM**: OpenAI GPT-4o **or** Anthropic Claude (configurable)
- **Backend**: FastAPI + slowapi (rate limiting)
- **Frontend**: React.js + axios
- **Language**: Python 3.10+

## 📁 Project Structure

```
debate-system/  (this repo)
├── backend/
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base_agent.py     # Shared LLM client + error handling
│   │   ├── optimist.py
│   │   ├── critic.py
│   │   ├── fact_checker.py
│   │   └── judge.py          # Returns structured JSON verdict
│   ├── graph/
│   │   ├── __init__.py
│   │   └── debate_workflow.py # LangGraph StateGraph
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py         # Pydantic models
│   ├── main.py                # FastAPI app (POST /debate, GET /health)
│   ├── config.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── QuestionInput.js
│   │   │   ├── DebateViewer.js
│   │   │   ├── AgentCard.js
│   │   │   ├── FinalResult.js
│   │   │   └── LoadingSpinner.js
│   │   ├── App.js
│   │   ├── App.css
│   │   ├── index.js
│   │   └── index.css
│   ├── Dockerfile
│   ├── package.json
│   └── README.md
├── .env.example
├── docker-compose.yml
└── README.md
```

## 🚀 Quick Start

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure your API key
cp ../.env.example .env        # then edit .env and add your key

python main.py                 # → http://localhost:8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm start                      # → http://localhost:3000
```

### 3. (Optional) Docker

```bash
cp .env.example .env           # add your API key
docker compose up --build
```

## 🔑 Configuration (.env)

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_PROVIDER` | `openai` or `anthropic` | `openai` |
| `OPENAI_API_KEY` | OpenAI key (if provider=openai) | — |
| `OPENAI_MODEL` | OpenAI model | `gpt-4o` |
| `ANTHROPIC_API_KEY` | Anthropic key (if provider=anthropic) | — |
| `ANTHROPIC_MODEL` | Anthropic model | `claude-3-5-sonnet-20241022` |
| `LLM_TEMPERATURE` | Sampling temperature | `0.7` |
| `LLM_MAX_TOKENS` | Max tokens per agent | `800` |
| `RATE_LIMIT_PER_MINUTE` | API rate limit per IP | `10` |
| `CORS_ORIGINS` | Allowed origins | `*` |

## 🌐 API Reference

### `GET /health`
Health check (no LLM call).
```json
{ "status": "ok", "provider": "openai", "model": "gpt-4o" }
```

### `POST /debate`
Run the full debate.

**Request:**
```json
{ "question": "Should I learn Python or JavaScript in 2026?" }
```

**Response:**
```json
{
  "question": "Should I learn Python or JavaScript in 2026?",
  "debate_results": [
    { "agent_name": "Optimist", "response": "...", "timestamp": "2026-06-07T10:00:00Z" },
    { "agent_name": "Critic", "response": "...", "timestamp": "2026-06-07T10:00:05Z" },
    { "agent_name": "Fact-Checker", "response": "...", "timestamp": "2026-06-07T10:00:12Z" }
  ],
  "final_verdict": {
    "conclusion": "...",
    "confidence_score": 78,
    "contradictions": ["contradiction 1", "contradiction 2"],
    "reasoning_chain": "1) ... 2) ... 3) ..."
  }
}
```

> Test it quickly:
> ```bash
> curl -X POST http://localhost:8000/debate \
>   -H "Content-Type: application/json" \
>   -d '{"question": "Is remote work better than office work?"}'
> ```

## 🧪 Sample Questions

- "Should I learn Python or JavaScript in 2026?"
- "Is remote work better than office work?"
- "Should I invest in cryptocurrency?"

## 🛡️ Design Notes

- **Error resilience**: if any single agent fails (rate limit, network),
  the workflow records a fallback message and **continues** with the
  remaining agents (requirement #3).
- **Robust JSON parsing**: the Judge is asked for strict JSON; a defensive
  parser handles markdown fences, surrounding prose, and bad types.
- **Honest fact-checking**: the Fact-Checker is instructed NOT to fabricate
  precise statistics or fake citations, and to label unverifiable claims.
- **Rate limiting**: per-IP via `slowapi` (requirement #4).

## ✅ Status

- [x] LangGraph sequential workflow
- [x] OpenAI + Anthropic support
- [x] Error handling (continue on agent failure)
- [x] Rate limiting
- [x] React UI: dark/light mode, typing animation, collapsible cards, copy button, example questions
- [x] Docker Compose

---

Built with LangGraph · FastAPI · React.

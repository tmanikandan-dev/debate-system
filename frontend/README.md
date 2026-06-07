# AI Debate System — Frontend

React.js frontend for the Multi-Agent Research Debate System.

## Features
- Clean, modern UI with **dark / light mode** (persisted to localStorage)
- **Typing animation** for each agent's response
- **Expandable / collapsible** agent cards
- **Copy result** button for the final verdict
- **Example question** buttons
- Circular **confidence-score gauge**

## Setup

```bash
cd frontend
npm install
npm start
```

The app runs at **http://localhost:3000**.

During development, requests to `/debate` are proxied to the backend at
`http://localhost:8000` (configured via the `proxy` field in `package.json`).

To point at a different backend, set an environment variable before starting:

```bash
REACT_APP_API_URL=http://your-backend-host:8000 npm start
```

## Build for production

```bash
npm run build
```

## Component overview

| Component | Purpose |
|-----------|---------|
| `App.js` | Root: state, theme, API calls |
| `QuestionInput.js` | Question form + example buttons |
| `DebateViewer.js` | Renders the list of agent responses |
| `AgentCard.js` | One agent card with typing animation |
| `FinalResult.js` | Judge verdict, confidence gauge, copy button |
| `LoadingSpinner.js` | Loading animation |

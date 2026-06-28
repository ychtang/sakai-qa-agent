# Sakai QA Agent
Sakai QA Agent is an autonomous testing agent that executes QA workflows from natural language instructions. It features live visualization of tests in a Chromium window, monitors console errors in real-time, and delivers comprehensive feedback upon completion.

## How to Run the Agent Locally
1. **Start the Backend - Terminal 1:**
```bash
% pwd
/<repo>/sakai-qa-agent
% source .venv/bin/activate
% cd backend
% pwd
/<repo>/sakai-qa-agent/backend
% python main.py
```

2. **Start the Frontend - Terminal 2:**
```bash
% cd frontend
% pwd
/<repo>/sakai-qa-agent/frontend
% python -m http.server 8080
```

3. **The agent is now running at:** [http://localhost:8080](http://localhost:8080)
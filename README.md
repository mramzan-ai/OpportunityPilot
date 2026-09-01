
# Agentic AI Course Portfolio

This repository contains Projects 1–6 in the required order and preserves the completed **OpportunityPilot** work as `project-07-final/`. Each track uses a separate folder, domain, README, CLI entry point, and Streamlit interface.

## Portfolio

| Project | Domain | Main concepts |
|---|---|---|
| 01 | Campus event planning | ReAct-style task decomposition, tools, LangChain |
| 02 | Scholarship guidance | Agentic RAG, Chroma-ready retrieval, LangGraph design |
| 03 | Campus maintenance | Multi-agent coordination, LangGraph, tools |
| 04 | Student document validation | Structured extraction, validation, RAG design |
| 05 | Attendance notifications | Email/notification drafting, tools, approval guardrails |
| 06 | University Telegram helpdesk | Telegram architecture, LangGraph routing, tools |
| 07 | OpportunityPilot | Existing independent final project, preserved unchanged |

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add a Groq API key only to `.env` locally. Never commit `.env`, tokens, or credentials. All Projects 1–6 run in a clearly labeled offline demo mode without a key and switch to Groq generation when configured.

## Run any project

```bash
streamlit run project-01-task-execution-agent/app.py
python project-01-task-execution-agent/main.py
```

Replace the folder name with Projects 2–6. Each project README contains its domain, workflow, tools, guardrails, and example use. Project 7 retains its original README, tests, architecture documentation, and video.

## Originality and demonstration

The six new projects use distinct university-centered problems and explicit safety/approval boundaries rather than copying a single tutorial application. Be prepared to explain the selected domain, agent roles, tool workflow, fallback behavior, and how Groq can be configured.

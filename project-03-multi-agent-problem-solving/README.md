
# Campus Maintenance Multi-Agent System

**Domain:** University facilities support  
**Required track:** Multi-agent workflows, LangGraph coordination, tool calling

## Problem and solution
Coordinate intake, diagnosis, scheduling, and quality review for a campus maintenance request. The implementation separates agent logic in `agent.py`, a CLI in `main.py`, and a functional Streamlit interface in `app.py`. It uses an explicit tool-oriented workflow and a transparent offline fallback when `GROQ_API_KEY` is absent.

## Run
From the repository root, install `-r requirements.txt`, copy `.env.example` to `.env`, then run `streamlit run project-03-multi-agent-problem-solving/app.py` or `python project-03-multi-agent-problem-solving/main.py`.

## Tools
`triage_agent, technician_agent, scheduler_agent, reviewer_agent`

The demo never sends messages or performs irreversible actions without an explicit human approval step.

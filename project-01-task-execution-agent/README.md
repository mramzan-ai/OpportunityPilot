
# Campus Event Task Execution Agent

**Domain:** University event planning  
**Required track:** ReAct-style planning, tool calling, LangChain

## Problem and solution
Turn a campus event goal into an ordered execution plan using specialized tools. The implementation separates agent logic in `agent.py`, a CLI in `main.py`, and a functional Streamlit interface in `app.py`. It uses an explicit tool-oriented workflow and a transparent offline fallback when `GROQ_API_KEY` is absent.

## Run
From the repository root, install `-r requirements.txt`, copy `.env.example` to `.env`, then run `streamlit run project-01-task-execution-agent/app.py` or `python project-01-task-execution-agent/main.py`.

## Tools
`calendar_check, budget_estimate, venue_lookup`

The demo never sends messages or performs irreversible actions without an explicit human approval step.

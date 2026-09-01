
# Scholarship Decision Agent

**Domain:** University scholarship guidance  
**Required track:** Agentic RAG, Chroma-ready knowledge retrieval, LangGraph design

## Problem and solution
Use a small private scholarship knowledge base to explain eligibility and next steps. The implementation separates agent logic in `agent.py`, a CLI in `main.py`, and a functional Streamlit interface in `app.py`. It uses an explicit tool-oriented workflow and a transparent offline fallback when `GROQ_API_KEY` is absent.

## Run
From the repository root, install `-r requirements.txt`, copy `.env.example` to `.env`, then run `streamlit run project-02-knowledge-decision-agent/app.py` or `python project-02-knowledge-decision-agent/main.py`.

## Tools
`retrieve_policy, check_deadline, explain_decision`

The demo never sends messages or performs irreversible actions without an explicit human approval step.

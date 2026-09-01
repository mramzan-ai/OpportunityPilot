
# University Helpdesk Telegram Agent

**Domain:** University student helpdesk  
**Required track:** Telegram bot architecture, LangGraph routing, agent + tools

## Problem and solution
Route a student helpdesk message to the correct knowledge or service tool and produce a safe response. The implementation separates agent logic in `agent.py`, a CLI in `main.py`, and a functional Streamlit interface in `app.py`. It uses an explicit tool-oriented workflow and a transparent offline fallback when `GROQ_API_KEY` is absent.

## Run
From the repository root, install `-r requirements.txt`, copy `.env.example` to `.env`, then run `streamlit run project-06-telegram-assistant/app.py` or `python project-06-telegram-assistant/main.py`.

## Tools
`route_intent, search_faq, create_ticket`

The demo never sends messages or performs irreversible actions without an explicit human approval step.

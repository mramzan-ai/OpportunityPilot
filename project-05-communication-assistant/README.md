
# Student Attendance Communication Assistant

**Domain:** University attendance notifications  
**Required track:** Email automation, notifications, tool calling, approval guardrail

## Problem and solution
Prepare a respectful attendance notification when a defined threshold is reached. The implementation separates agent logic in `agent.py`, a CLI in `main.py`, and a functional Streamlit interface in `app.py`. It uses an explicit tool-oriented workflow and a transparent offline fallback when `GROQ_API_KEY` is absent.

## Run
From the repository root, install `-r requirements.txt`, copy `.env.example` to `.env`, then run `streamlit run project-05-communication-assistant/app.py` or `python project-05-communication-assistant/main.py`.

## Tools
`check_threshold, draft_email, draft_push_notification`

The demo never sends messages or performs irreversible actions without an explicit human approval step.

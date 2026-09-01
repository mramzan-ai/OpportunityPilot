
# University Document Processing Agent

**Domain:** Student document validation  
**Required track:** Document extraction, Pydantic-style structured validation, RAG/Chroma design

## Problem and solution
Extract and validate structured fields from a student document before routing it for review. The implementation separates agent logic in `agent.py`, a CLI in `main.py`, and a functional Streamlit interface in `app.py`. It uses an explicit tool-oriented workflow and a transparent offline fallback when `GROQ_API_KEY` is absent.

## Run
From the repository root, install `-r requirements.txt`, copy `.env.example` to `.env`, then run `streamlit run project-04-document-processing/app.py` or `python project-04-document-processing/main.py`.

## Tools
`extract_fields, validate_schema, retrieve_policy`

The demo never sends messages or performs irreversible actions without an explicit human approval step.

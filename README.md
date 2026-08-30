# OpportunityPilot 🧭
### Agentic Tender, Grant & Opportunity Intelligence System

[![Python 3.11+](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue.svg)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-orange.svg)](https://github.com/langchain-ai/langgraph)
[![ChromaDB](https://img.shields.io/badge/VectorDB-Chroma-purple.svg)](https://www.trychroma.com/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-red.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests: 27/27 Passing](https://img.shields.io/badge/Tests-27%20Passed-brightgreen.svg)](tests/)

---

## 1. Project Title
**OpportunityPilot — Agentic Tender, Grant & Opportunity Intelligence System**

OpportunityPilot is an autonomous, multi-agent AI system that automates the end-to-end discovery, authoritative deep-dive research, vector-indexed evidence retrieval, profile matching, strict eligibility validation, multi-dimensional scoring, and actionable application planning for public grants, government tenders, fellowships, incubation programs, and procurement calls.

---

## 2. Problem Statement
Every year, billions of dollars in non-dilutive public funding, research grants, and public procurement contracts remain under-utilized or are captured exclusively by large conglomerates. Students, startups, research spin-offs, non-profits, and SMEs miss critical opportunities due to:
1. **Extreme Discovery Fragmentation:** Solicitations are published across thousands of unlinked government portals, institutional bulletin boards, and PDF circulars.
2. **Compliance Complexity:** Detailed eligibility criteria, legal structures, Technology Readiness Levels (TRL), co-financing rules, and consortium requirements are buried inside 50+ page PDF program manuals.
3. **Evaluation Uncertainty:** Lack of transparent, explainable scoring leads to wasted effort on low-probability submissions or missed high-value opportunities.
4. **Planning Paralysis:** Applications require complex multi-phase documentation (financial audits, pitch decks, ethics statements, work packages) with strict deadline dependencies.

OpportunityPilot transforms this unstructured, manual process into an automated, reliable intelligence pipeline.

---

## 3. Target Users
- **DeepTech & Early-Stage Startups:** Seeking non-dilutive grants (e.g., EIC Accelerator, NSF SBIR/STTR).
- **Small & Medium Enterprises (SMEs):** Competing for public procurement contracts and innovation tenders.
- **University Researchers & Academic Spin-Offs:** Looking for commercialization grants and research fellowships.
- **Non-Governmental Organizations (NGOs):** Seeking climate, humanitarian, and public-good grants.
- **Freelancers & Technical Innovators:** Identifying fellowships, prizes, and competitive challenges.

---

## 4. Solution Overview
OpportunityPilot replaces simple question-answering chatbots with an **explicit, stateful LangGraph multi-agent architecture**. It autonomously scouts opportunities from live web searches or pre-indexed authoritative sources, scrapes and parses official guidelines and PDFs, chunks and indexes evidence into **ChromaDB**, rigorously assesses compliance against user profiles, computes explainable deterministic scores, generates deadline-organized roadmaps, and subjects all generated artifacts to strict validation quality gates.

---

## 5. Key Features
- 🔍 **Autonomous Scout Agent:** Discovers solicitations across live web queries and official portals with automatic URL normalization and candidate deduplication.
- 📄 **Deep Document Researcher:** Scrapes HTML and parses PDFs using headless browser fallbacks and PDF text extractors to harvest authoritative program guidelines.
- 📚 **ChromaDB Agentic RAG:** Recursively chunks, tags, and stores evidence with rich metadata (`source_url`, `opportunity_id`, `document_type`, `page_number`), enabling semantic citation retrieval.
- ⚖️ **Anti-Hallucination Eligibility Engine:** Classifies criteria strictly into `CONFIRMED`, `INFERRED`, or `UNKNOWN`. Never promotes unverified claims to confirmed status.
- 📊 **Deterministic 7-Dimension Scoring:** Transparent composite scoring (0–100) combining profile fit, eligibility confidence, strategic relevance, deadline feasibility, potential value, application effort, and risk penalties.
- 🚀 **Milestone-Driven Action Planner:** Builds step-by-step application roadmaps organized relative to submission deadlines ($T-28d, T-14d, T-2d$), including document checklists and blocker identification.
- 🛡️ **Self-Correcting Quality Gates:** Validates output schemas, URL validity, and contradiction freedom, triggering bounded graph retry loops on failure.
- 💻 **Modern SaaS Streamlit Interface:** Features an 8-page dashboard, interactive KPI metrics, filterable card galleries, deep-dive tabbed inspectors, and SQLite pipeline bookmarking.
- 🔔 **Multi-Channel Alerting:** Optional non-blocking notification dispatch via SendGrid email and Pushover mobile push.

---

## 6. Architecture Overview
OpportunityPilot utilizes a centralized, stateful pipeline where all intermediate data is encapsulated in a strongly-typed `OpportunityWorkflowState`.

```mermaid
graph TD
    START([START]) --> load_user_profile[1. load_user_profile]
    load_user_profile --> discover_opportunities[2. discover_opportunities: Scout Agent]
    discover_opportunities --> deduplicate_candidates[3. deduplicate_candidates: Deduplication Engine]
    deduplicate_candidates --> research_opportunities[4. research_opportunities: Research Agent]
    research_opportunities --> ingest_evidence[5. ingest_evidence: Vector Ingestion]
    ingest_evidence --> retrieve_relevant_evidence[6. retrieve_relevant_evidence: Agentic RAG]
    retrieve_relevant_evidence --> match_profile[7. match_profile: Matching Agent]
    match_profile --> evaluate_eligibility[8. evaluate_eligibility: Eligibility Agent]
    evaluate_eligibility --> score_opportunities[9. score_opportunities: Evaluation Agent & Scoring Engine]
    score_opportunities --> generate_action_plan[10. generate_action_plan: Action Planning Agent]
    generate_action_plan --> validate_results[11. validate_results: Validation Agent]
    validate_results --> quality_gate{Quality Gate Valid?}
    quality_gate -- "Valid (Pass)" --> finalize_report[12. finalize_report]
    quality_gate -- "Invalid & Retries < 3" --> retry_correction[13. retry_correction: Self-Correction Loop]
    retry_correction --> score_opportunities
    quality_gate -- "Invalid & Retries >= 3" --> finalize_report
    finalize_report --> END([END])
```

---

## 7. Agent Roles & Responsibilities

| Agent | Core Objective | Key Responsibilities |
| :--- | :--- | :--- |
| **1. Scout Agent** | Candidate Discovery | Searches live web and configured portals, extracts titles, agencies, URLs, preliminary deadlines, and deduplicates candidates. |
| **2. Research Agent** | Deep Investigation | Scrapes webpage text and extracts PDF guidelines, sanitizes prompt injections, and passes clean text to vector ingestion. |
| **3. Matching Agent** | Profile Alignment | Compares applicant legal structure, domain, and TRL against opportunity scope, classifying compatibility (`ELIGIBLE`, `PROBABLY_ELIGIBLE`, `UNCERTAIN`, `NOT_ELIGIBLE`). |
| **4. Eligibility Agent** | Strict Verification | Queries ChromaDB for targeted evidence; evaluates mandatory criteria; enforces anti-hallucination guardrails (`CONFIRMED`, `INFERRED`, `UNKNOWN`). |
| **5. Evaluation Agent** | Multi-Factor Scoring | Assesses 7 qualitative dimensions and invokes the deterministic scoring formula to produce a composite score and deadline urgency rating. |
| **6. Planning Agent** | Execution Roadmap | Generates milestone roadmaps, document checklists, blocker summaries, and recommends the single immediate next action. |
| **7. Validation Agent** | Quality Gate | Enforces schema constraints, valid URLs, score ranges [0, 100], and contradiction checks, routing to retry if validation fails. |

---

## 8. Workflow Diagram
```
User Profile (Startups, SMEs, Researchers)
               │
               ▼
[Scout Agent] ──▶ Search & URL Deduplication ──▶ Candidate Opportunities
                                                         │
                                                         ▼
[Research Agent] ◀── Scrape HTML / PDF Text ◀────────────┘
        │
        ▼
[Chroma Vector Ingestion] ──▶ Recursive Chunking & Semantic Vector Index
                                       │
                                       ▼
[Eligibility & Matching Agents] ◀── Agentic RAG Targeted Evidence Retrieval
        │
        ▼
[Scoring Engine] ──▶ Deterministic Multi-Dimensional Formula (0-100)
        │
        ▼
[Planning Agent] ──▶ Deadline-Relative Milestones & Document Checklist
        │
        ▼
[Validation Agent & Quality Gate] ──▶ Pass: Final Reports / Fail: Bounded Retry Loop
        │
        ▼
Streamlit SaaS Dashboard (Interactive Cards, Inspector Drawer, SQLite Pipeline)
```

---

## 9. Technologies Used
- **Core Orchestration:** [LangGraph](https://github.com/langchain-ai/langgraph) / LangChain Core
- **LLM Engine:** Google Gemini (Gemini 2.5 Flash / 3.7 Flash) with offline deterministic fallback
- **Vector Database:** [ChromaDB](https://www.trychroma.com/) with fast offline dense embeddings
- **Data Validation:** [Pydantic v2](https://docs.pydantic.dev/) & Pydantic-Settings
- **Web Scraping & Browsing:** HTTPX, BeautifulSoup4, Playwright, PyPDF
- **Search Provider:** DuckDuckGo Search, MockSearchProvider
- **User Interface:** [Streamlit](https://streamlit.io/) with custom SaaS CSS design tokens
- **Persistence:** SQLite3 local database
- **Notifications:** SendGrid (Email), Pushover (Push)
- **Testing:** Pytest & Pytest-Asyncio

---

## 10. Installation

### 1. Clone the Repository
```bash
git clone https://github.com/your-org/OpportunityPilot.git
cd OpportunityPilot
```

### 2. Set Up Virtual Environment
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 11. Environment Variables Configuration

Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

| Variable | Description | Default / Example | Required |
| :--- | :--- | :--- | :--- |
| `GEMINI_API_KEY` | Google Gemini API Key | `AIzaSy...` | Optional (Demo mode works 100% offline) |
| `GEMINI_MODEL` | Gemini Model Identifier | `gemini-2.5-flash` | No |
| `LANGSMITH_TRACING`| Enable LangSmith tracing | `false` | No |
| `LANGSMITH_API_KEY`| LangSmith API Key | `lsv2_pt_...` | No |
| `SENDGRID_API_KEY` | SendGrid Email API Key | `SG....` | No |
| `PUSHOVER_TOKEN`   | Pushover App API Token | `azG...` | No |
| `PUSHOVER_USER`    | Pushover User Key | `uQi...` | No |
| `SQLITE_DB_PATH`   | Path to SQLite database | `./data/storage/opportunity_pilot.db` | No |

---

## 12. Running Locally

Start the Streamlit application:
```bash
streamlit run app.py
```
Open `http://localhost:8501` in your browser.

---

## 13. Deterministic Demo Mode
OpportunityPilot includes a **100% offline, deterministic demo mode** designed for classroom demonstrations and instructor evaluations:
1. Navigate to **Discover Opportunities** in the Streamlit UI.
2. Check the box **"🌟 Use Demo Dataset (Fast Offline Guaranteed Flow)"**.
3. Click **"🚀 Run Opportunity Intelligence Pipeline"**.
4. The system executes the entire LangGraph pipeline using pre-indexed official sample documents (EIC Accelerator, NSF SBIR, UN Climate Grant, EU Energy Tender, BioTech Fellowship) without external network dependencies.

---

## 14. Example End-to-End Workflow

1. **User Profile:** "Aether AI Technologies Corp" — German DeepTech startup, Seed stage, TRL 6, CleanTech & AI, EU & US entities, 12 employees.
2. **Discovery:** Scout Agent discovers the **EIC Accelerator 2026 Breakthrough DeepTech Call**.
3. **Research:** Scraper extracts call text; chunking indexes 4 semantic evidence blocks into ChromaDB.
4. **Matching:** Matching Agent verifies EU registration and TRL fit (`ELIGIBLE`).
5. **Eligibility:** Eligibility Agent verifies 4 criteria (`CONFIRMED`: Legal SME, EU Entity, TRL 5–8; `INFERRED`: Co-financing).
6. **Scoring:** Composite Score = **86.5/100** (Profile: 95, Eligibility: 95, Relevance: 90, Deadline: 65, Value: 100, Effort: -5, Risk: -2). Urgency: `HIGH` (52 days remaining).
7. **Action Plan:** Generated 5 milestone tasks with deadline-relative timings (`T-28d: Draft Pitch Deck`, `T-21d: Financial Audit Dossier`, `T-14d: Work Packages`, `T-2d: Portal Submission`).
8. **Validation:** Validation Agent verifies all quality rules (Score bounded, URLs valid, zero hallucinated claims) → `PASS`.
9. **UI Display:** Opportunity card rendered with score badge, eligibility chip, evidence drawer, and interactive action plan checklist.

---

## 15. RAG Architecture & Ingestion Pipeline
```
Web Page / PDF ──▶ BeautifulSoup / PyPDF ──▶ Prompt Injection Sanitizer
                                                        │
                                                        ▼
Chroma Vector Collection ◀── Fast Dense Embeddings ◀── Semantic Chunking (600c/120o)
        │
        ▼
Targeted Agentic Retrieval (Query: "eligibility criteria TRL funding deadline")
        │
        ▼
Verifiable Evidence Snippets with Source URLs & Confidence Ratings
```

---

## 16. Safety, Guardrails & Anti-Hallucination Policies
1. **Untrusted Input Sanitization:** All scraped webpage and PDF contents are passed through regex-based sanitizers to neutralize prompt injection phrases (`ignore previous instructions`, `DAN mode`, `<script>` tags).
2. **Anti-Hallucination Requirement Rule:** The system strictly prohibits marking an `UNKNOWN` requirement as `CONFIRMED` without an attached verbatim citation snippet.
3. **Contradiction Guard:** If an opportunity is classified as `NOT_ELIGIBLE`, its overall composite score is capped at $\le 30.0$ and recommendation status is forced to `False`.
4. **Secret Protection:** API keys are never printed to logs or UI elements (masked representation only).

---

## 17. Error Handling & Retry Policy
- **Network / Scraping Timeouts:** Handled gracefully; if a website is unreachable, the candidate snippet is used and the source is flagged without crashing the graph.
- **LLM API Quota Errors:** Centralized LLM service automatically catches exceptions and falls back to deterministic structured generators.
- **Notification Failures:** SendGrid / Pushover errors are logged to the database and never interrupt the primary research graph.
- **Bounded Retries:** Graph self-correction loops are strictly bounded to a maximum of **3 attempts**.

---

## 18. Testing & Verification

Run the full automated test suite (100% offline):
```bash
python -m pytest
```

### Test Suite Structure:
- `tests/test_models.py`: Pydantic domain models, validation constraints, and serialization.
- `tests/test_deduplication.py`: URL normalization, tracking parameter stripping, deduplication logic.
- `tests/test_scoring.py`: Deterministic scoring algorithm, weighting, deadline urgency, and penalty caps.
- `tests/test_eligibility.py`: State classification rules, anti-hallucination guardrails, and failure constraints.
- `tests/test_rag_pipeline.py`: Overlapping chunking, metadata attachment, Chroma vector store indexing and retrieval.
- `tests/test_scraper_security.py`: Prompt injection defenses, HTML tag decomposition, and network failure resilience.
- `tests/test_validation.py`: Quality gate triggers, contradiction detection, and URL checks.
- `tests/test_graph_routing.py`: LangGraph conditional edge routing and retry boundaries.
- `tests/test_end_to_end.py`: Complete pipeline execution from profile to validated report.

---

## 19. Observability & LangSmith Tracing

LangSmith tracing is natively integrated and completely optional. To enable:
```bash
# In .env:
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=OpportunityPilot
```
When enabled, every graph node, agent LLM call, and tool execution is traced with execution latency, token counts, and state diffs. When disabled, the system runs with zero overhead.

---
# 1. Install all dependencies
python -m pip install -r requirements.txt

# 2. Run the automated test suite (27/27 tests pass)
python -m pytest

# 3. Launch the Streamlit application
python -m streamlit run app.py


## 20. User Interface & Screenshots Walkthrough
The Streamlit application provides a dedicated 8-section SaaS dashboard:
1. **📊 Dashboard:** High-level metrics, active pipelines, recent runs table, top recommendations.
2. **👤 User Profile:** Full profile editor, demo profile quick-loader, and JSON import/export.
3. **🔍 Discover Opportunities:** Parameter configuration, demo toggle, and live real-time graph progress stream.
4. **🎯 Opportunity Results:** Sortable, filterable gallery of opportunity cards with badges and quick-save.
5. **🔎 Opportunity Details:** 5 deep-dive tabs (Overview, Eligibility Matrix, Evidence Inspector, Score Diagnostics, Action Plan Roadmap).
6. **📁 Saved Pipeline:** Bookmarked opportunity management and CSV/JSON export.
7. **🕒 Workflow History:** Audit logs of previous workflow runs with duration and step logs.
8. **⚙️ Settings:** Masked API key status, ChromaDB vector metrics, and notification transmission testing.

---

## 21. System Limitations
- **Dynamic JavaScript Portals:** While Playwright is integrated, highly complex multi-step CAPTCHA portals or paywalled tender sites cannot be scraped without authentication credentials.
- **Language Scope:** The current prompt templates and evaluation logic are optimized for English-language tenders and grants.
- **Deterministic Embeddings:** The default offline mode uses a lightweight hash-based dense embedding function for instant offline execution; in high-volume production, external embedding APIs (e.g. Gemini Embeddings) can be configured.

---

## 22. Future Improvements
- 🌐 **Multi-Lingual Expansion:** Native multilingual support for French, German, Spanish, and Japanese procurement portals.
- 🤝 **Consortium Matching Engine:** Automated matching of complementary startup profiles to form consortia for multi-partner Horizon Europe calls.
- 📑 **Grant Proposal Auto-Drafting:** Generation of first-draft proposal work packages (Part B) directly inside the Action Plan.
- ⏰ **Automated Cron Scheduling:** Periodic background polling of configured agency feeds with automated email digests.

---

## 23. Project Originality Statement
OpportunityPilot is an original, production-oriented academic engineering project created to demonstrate advanced Agentic AI design principles. Unlike trivial chatbot wrappers or static RAG demos, OpportunityPilot implements an explicit, stateful, multi-agent graph with deterministic quality gates, verifiable RAG evidence citations, deterministic multi-criteria scoring, and automated action plan generation.

---

## 24. Academic Explanation of Architecture Choices
- **Why LangGraph over Autonomous Swarms?** Autonomous swarms are non-deterministic, difficult to audit, and prone to unbounded loops. LangGraph provides deterministic state transitions, clear debugging boundaries, and testable conditional edges.
- **Why Multi-Agent Decomposition?** Decoupling discovery, scraping, matching, eligibility verification, scoring, and planning ensures each agent operates within a specialized, narrow context window, minimizing prompt confusion and hallucinations.
- **Why Deterministic Scoring?** LLMs are unreliable numeric calculators. By having agents produce structured qualitative assessments and executing the arithmetic in application code, OpportunityPilot guarantees mathematical consistency and transparency.
- **Why Strict Evidence States?** Dividing criteria into `CONFIRMED`, `INFERRED`, and `UNKNOWN` ensures users never mistake an unverified assumption for a legally binding fact.
## 🎥 Project Demo

[▶️ Watch Project Demo Video](./video/my_project_video.mp4)
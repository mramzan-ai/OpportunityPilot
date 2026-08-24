# OpportunityPilot — User Guide & Demonstration Walkthrough

This guide provides step-by-step instructions for installing, configuring, running, and demonstrating **OpportunityPilot**.

---

## 1. Quickstart & Installation

### Prerequisites
- Python 3.11+ (Python 3.11, 3.12, 3.13, 3.14 supported)
- Git

### Installation Steps
```bash
# 1. Clone or navigate to the repository
cd OpportunityPilot

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables (Optional for Demo Mode)
cp .env.example .env
```

---

## 2. Running the Application

Launch the Streamlit SaaS dashboard:
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 3. Instructor / Academic Demonstration Script

Follow this 5-minute walkthrough to demonstrate all Agentic AI capabilities:

### Step 1: Dashboard Overview
1. Open the **Dashboard** page.
2. View high-level metrics: Discovered Opportunities, Strong Matches, Urgent Deadlines, and Active Saved Pipeline.
3. Review the **Recent Workflow Executions** audit table.

### Step 2: Configure Applicant Profile
1. Navigate to **User Profile** (`👤 User Profile`).
2. Click **"Reset to Demo Profile"** to load the pre-configured DeepTech startup: **Aether AI Technologies Corp** (Germany, Series Seed, TRL 6, CleanTech & AI).
3. Inspect the organization's capabilities, TRL, and compliance flags (EU Entity, US Entity, Prior Grants).

### Step 3: Run Discovery Workflow
1. Navigate to **Discover Opportunities** (`🔍 Discover Opportunities`).
2. Check the box **"🌟 Use Demo Dataset (Fast Offline Guaranteed Flow)"**.
3. Click **"🚀 Run Opportunity Intelligence Pipeline"**.
4. Observe the live real-time execution stream as LangGraph transitions across each node:
   - `load_user_profile` → `discover_opportunities` → `deduplicate_candidates` → `research_opportunities` → `ingest_evidence` → `retrieve_relevant_evidence` → `match_profile` → `evaluate_eligibility` → `score_opportunities` → `generate_action_plan` → `validate_results` → `finalize_report`.

### Step 4: Explore Opportunity Cards
1. Navigate to **Opportunity Results** (`🎯 Opportunity Results`).
2. Sort by **Overall Score** or filter by **Eligibility Status**.
3. Inspect the top recommended opportunity: **EIC Accelerator 2026 Breakthrough DeepTech Call** (Score ~85/100).
4. Click **"☆ Save to Pipeline"** on one or more opportunities.

### Step 5: Deep-Dive Details Inspection
1. Click **"🔍 Deep Dive Details"** on the EIC Accelerator opportunity.
2. Switch between the 5 analysis tabs:
   - **Overview & Call Text:** Objectives, funding tiers, and official portal links.
   - **Eligibility Matrix:** Table of verified criteria (`CONFIRMED`, `INFERRED`, `UNKNOWN`). Note that no unproven criterion is marked as confirmed.
   - **Evidence Inspector (RAG):** Verbatim evidence citations extracted from ChromaDB.
   - **Score Diagnostics:** Deterministic breakdown across 7 dimensions with explainable rationales.
   - **Action Plan & Roadmap:** Immediate next action, required documents checklist, and milestone execution tasks.

### Step 6: Pipeline Management & System Settings
1. Navigate to **Saved Pipeline** (`📁 Saved Pipeline`) to inspect bookmarked opportunities and export them to CSV or JSON.
2. Navigate to **Workflow History** (`🕒 Workflow History`) to review audit logs and execution durations.
3. Navigate to **Settings** (`⚙️ Settings`) to inspect masked API keys, ChromaDB vector metrics, and test alert transmissions.

---

## 4. Running Automated Tests

Run the complete offline pytest test suite:
```bash
python -m pytest
```
All unit, integration, and end-to-end graph tests execute offline without requiring active external API keys.

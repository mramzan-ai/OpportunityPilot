# OpportunityPilot — Architecture & Engineering Design

This document provides a comprehensive academic and engineering rationale for the architectural decisions, design patterns, and safety guardrails implemented in **OpportunityPilot**.

---

## 1. Executive Summary & Problem Formulation

In public procurement, grant funding, and research fellowships, opportunities are distributed across thousands of fragmented websites, PDF guidelines, and procurement portals. Potential applicants (startups, SMEs, researchers, NGOs) face significant overhead:
1. **Discovery Fragmentation:** Missed deadlines and lost grants due to decentralized announcement channels.
2. **Information Overload:** Complex legal and technical eligibility criteria buried in 50+ page PDF program guidelines.
3. **Subjective Scoring:** Ad-hoc assessment of whether an opportunity is worth the extensive preparation effort.
4. **Planning Paralysis:** Absence of structured, milestone-oriented application roadmaps.

OpportunityPilot addresses this by orchestrating a **deterministic, multi-agent intelligence system** built on **LangGraph**, **ChromaDB Agentic RAG**, and **Google Gemini LLM**.

---

## 2. Why LangGraph for Multi-Agent Orchestration?

Uncontrolled "agent swarms" (where agents pass freeform messages in non-deterministic loops) suffer from compounding hallucinations, high latency, infinite loops, and unexplainable failure modes. 

### Key Architectural Advantages of LangGraph:
- **Explicit Stateful Graph:** State is encapsulated in a strongly-typed `OpportunityWorkflowState` dictionary, ensuring complete transparency and deterministic transitions across nodes.
- **Deterministic Node Execution:** Each agent functions as an isolated state transformer with predictable inputs and outputs.
- **Conditional Routing & Quality Gates:** Quality validation is enforced at graph edges before results reach the presentation layer.
- **Bounded Self-Correction Loops:** If validation detects schema violations or contradictory claims, the graph routes to a `retry_correction` node (bounded to a maximum of 3 attempts) rather than failing catastrophically or looping infinitely.
- **Resilience and Error Recovery:** Network or parser exceptions in individual nodes do not crash the orchestrator; degraded state is marked and passed gracefully.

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

## 3. Specialized Agent Roles and Responsibilities

OpportunityPilot employs 7 specialized agents with distinct operational boundaries:

| Agent | Core Objective | Input Context | Output Artifact |
| :--- | :--- | :--- | :--- |
| **1. Scout Agent** | Discover candidate opportunities across sources | User Profile, Search Parameters | List of `CandidateOpportunity` |
| **2. Research Agent** | Deep investigation of webpages, HTML, and PDFs | Candidate URLs, Scraped Texts | `ResearchedOpportunity`, Indexed Chunks |
| **3. Matching Agent** | Domain and structural fit analysis | Profile, Researched Opportunity | Compatibility Class, Alignment Rationale |
| **4. Eligibility Agent** | Strict requirement status classification | Retrieved Vector Evidence, Profile | `EligibilityAssessment` (`CONFIRMED`, `INFERRED`, `UNKNOWN`) |
| **5. Evaluation Agent** | Multi-dimensional scoring & urgency | Researched Opportunity, Eligibility | `OpportunityScore` (0-100), Urgency Rating |
| **6. Planning Agent** | Milestone roadmap & document checklist | Opportunity, Deadline, Blockers | `ApplicationPlan`, Action Items, Checklists |
| **7. Validation Agent** | Quality assurance & anti-hallucination checks | Complete Generated Artifacts | `ValidationResult` (PASS / RETRY_NEEDED) |

---

## 4. Agentic RAG & Vector Database Architecture

### Vector Ingestion Pipeline:
```
Raw Webpage / PDF Content
       ↓
Content Sanitization & Prompt Injection Neutralization
       ↓
Semantic Paragraph & Overlapping Chunking (600 chars, 120 overlap)
       ↓
Metadata Attachment (opportunity_id, title, source_url, doc_type, page_number)
       ↓
Embedding Generation & ChromaDB Collection Upsert
```

### Retrieval & Anti-Hallucination Policy:
- Similarity search queries are dynamically generated by the `EligibilityAgent` to retrieve verbatim evidence for specific criteria (e.g. geographical bounds, TRL thresholds, consortium rules).
- **Core Rule:** Requirement status is strictly classified as:
  - `CONFIRMED`: Backed by verbatim citation from indexed text and applicant profile.
  - `INFERRED`: Plausible deduction without direct proof.
  - `UNKNOWN`: Missing information.
- **Strict Guardrail:** The system **never** promotes `UNKNOWN` to `CONFIRMED` without verified citations.

---

## 5. Deterministic Scoring Algorithm

To avoid arbitrary LLM numeric hallucinations, final composite scores are computed deterministically by the `ScoringEngine`:

$$\text{Composite Score} = \frac{1}{0.80} \Big( 0.25 \cdot S_{\text{profile}} + 0.25 \cdot S_{\text{eligibility}} + 0.20 \cdot S_{\text{relevance}} + 0.10 \cdot S_{\text{deadline}} + 0.10 \cdot S_{\text{value}} - 0.05 \cdot P_{\text{effort}} - 0.05 \cdot P_{\text{risk}} \Big)$$

### Hard Constraints & Guardrails:
1. **Mandatory Failure Cap:** If an opportunity is classified as `NOT_ELIGIBLE` or fails any mandatory requirement, the composite score is strictly capped at $\le 30.0$ and `is_recommended` is forced to `False`.
2. **Score Bounds:** All component inputs and outputs are strictly bounded to $[0.0, 100.0]$.
3. **Explainability:** Each score component provides a concise qualitative rationale without hidden chain-of-thought tokens.

---

## 6. Security, Guardrails & Error Handling

- **Prompt Injection Defense:** Scraped webpage text is treated as untrusted data. Regular expressions and structural filters neutralize prompt injection phrases (e.g. `ignore previous instructions`, `DAN mode`, `<script>` tags).
- **Zero Secret Exposure:** API credentials are never logged, stored in client cookies, or rendered in UI elements (masked representation only).
- **Non-blocking Auxiliary Services:** Notification dispatch failures (SendGrid / Pushover) and scraping timeouts are caught and logged without aborting the primary LangGraph execution.
- **Offline Deterministic Fallback:** In the absence of live Gemini API keys or external network availability, the system operates deterministically using pre-packaged verified sample data and local vector embeddings.

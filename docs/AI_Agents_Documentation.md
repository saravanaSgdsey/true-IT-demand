# True ITDM Platform — AI Agents Documentation

**Prepared for:** True Corporation  
**Platform:** IT Demand Management (ITDM) — AI-Assisted Workflow  
**Powered by:** Azure OpenAI (GPT-4o & text-embedding-ada-002)  
**Version:** 1.0  
**Date:** June 2026

---

## Overview

The True ITDM Platform automates the end-to-end IT demand lifecycle using three purpose-built AI agents, each handling a specific stage in the workflow. Together, they eliminate manual bottlenecks, ensure data quality, and accelerate decision-making from initial demand intake through to a fully authored Business Requirements Document.

```
[Demand Intake]  →  [Agent 1: De-Duplication]  →  [Agent 2: DPI Scoring]  →  [Agent 3: BRD Generator]
       UC0                    UC1                          UC2                          UC3
```

---

## Agent 1 — De-Duplication AI Agent

### Purpose
Automatically detects whether a newly submitted IT demand already exists in the system — either as an exact duplicate or a near-identical request submitted by a different team. This prevents wasted effort in scoring and planning demands that are already being addressed.

### How It Works

The agent runs in **three sequential steps** every time a new demand is submitted:

#### Step 1 — Semantic Embedding Generation
The agent combines the demand's **title**, **description**, **business problem**, and **expected outcome** into a single text block and calls the **Azure OpenAI text-embedding-ada-002** model to produce a 1,536-dimensional numeric vector (embedding). This vector captures the semantic meaning of the demand — not just keywords, but the underlying intent.

#### Step 2 — Vector Similarity Scan
The embedding is compared against the stored embeddings of all existing demands using **cosine similarity**. Demands with a similarity score above **60%** are shortlisted as candidates for deeper review. The top 5 closest matches are selected.

#### Step 3 — LLM Deep Analysis
The shortlisted candidates and the new demand are passed to **GPT-4o** for a contextual reasoning analysis. The model is instructed to distinguish between:
- **True Duplicates** — same core business problem, same requested solution, same scope
- **Similar but Distinct** — same technology area but different business unit, scope, or problem

### Output
| Field | Description |
|---|---|
| `is_duplicate` | `true` / `false` |
| `duplicate_of_demand_id` | ID of the existing demand it duplicates (if any) |
| `similarity_score` | Confidence score between 0.0 and 1.0 |
| `duplicate_reason` | One-line reason if flagged |
| `agent_analysis` | Detailed 2–3 paragraph reasoning from GPT-4o |
| `recommendation` | One of: `MERGE_WITH_EXISTING`, `MARK_AS_DUPLICATE`, `PROCEED_AS_NEW`, `NEEDS_CLARIFICATION` |
| `similar_demands` | List of top matching demands with their similarity scores |

### Decision Threshold
A demand is automatically flagged as a **duplicate** when the cosine similarity is ≥ **0.85** and the LLM concurs. The human reviewer can override the decision before it is locked.

### Fallback Behaviour
If the Azure OpenAI API is unavailable, the agent falls back to a **deterministic mock embedding** (hash-based) and a **threshold-only decision** without LLM reasoning. All fallback decisions are labelled for human review.

---

## Agent 2 — DPI Scoring AI Agent

### Purpose
Objectively scores every unique IT demand across **six strategic dimensions** to produce a single composite **Demand Prioritization Index (DPI) score** (0–100). This score drives investment decisions — which demands to fast-track, approve, defer, or reject — removing subjectivity and committee politics from prioritisation.

### The DPI Framework

| # | Dimension | Weight | What It Measures |
|---|---|---|---|
| 1 | **Strategic Alignment** | 25% | How well the demand supports corporate strategy, digital transformation goals, and long-term vision |
| 2 | **Financial Value / ROI** | 20% | Expected cost savings, revenue generation, efficiency gains, and payback period |
| 3 | **Risk Impact** | 20% | Business risk if the demand is *not* addressed — compliance, operational, security, continuity |
| 4 | **Urgency** | 15% | Time-sensitivity driven by regulatory deadlines, contractual obligations, or competitive pressure |
| 5 | **Resource Feasibility** | 10% | Availability of skilled staff, vendor capacity, and competing project load |
| 6 | **Technical Feasibility** | 10% | Technical complexity, infrastructure compatibility, and technology readiness |

### Scoring Basis — What Data the LLM Uses

Every score is derived **exclusively from information submitted in the demand intake form**. GPT-4o receives no external data, no historical benchmarks, and no comparison against other demands. The quality of the score is therefore directly proportional to the completeness and specificity of the submission.

#### Input Fields Sent to GPT-4o

| Field | Form Section | Scoring Impact |
|---|---|---|
| **Title** | Basic Information | Sets context for all dimensions |
| **Description** | Basic Information | Primary source for scope and technical feasibility |
| **Department** | Basic Information | Informs strategic alignment and stakeholder context |
| **Business Unit** | Basic Information | Refines strategic and resource feasibility assessment |
| **Project Type** | Basic Information | Signals technical complexity and risk level |
| **Business Problem** | Business Case | **Highest impact** — drives Strategic Alignment, Risk Impact, and Urgency scores |
| **Expected Outcome** | Business Case | **Highest impact** — drives Financial Value and Strategic Alignment scores |
| **Affected Users** | Business Case | Amplifies Financial Value and Risk Impact scores |
| **Estimated Budget (USD)** | Estimates & Timeline | Input for Financial Value and Resource Feasibility |
| **Estimated Effort (days)** | Estimates & Timeline | Input for Resource Feasibility and Technical Feasibility |
| **Expected Start / End Dates** | Estimates & Timeline | Informs Urgency scoring |

> **Important:** The **Business Problem** and **Expected Outcome** fields carry the most weight across all six dimensions. Vague submissions (e.g., *"We need a new system"*) will result in conservative mid-range scores (5–6/10) because the model lacks evidence to justify higher marks. Quantified, specific submissions lead to more accurate and differentiated scores.

#### Per-Dimension Scoring Criteria

The table below details exactly what GPT-4o is instructed to look for when scoring each dimension:

| Dimension | Weight | Scoring Criteria (What GPT-4o Evaluates) | Example Signals That Raise the Score |
|---|---|---|---|
| **Strategic Alignment** | 25% | Explicit linkage to corporate strategy; alignment with digital transformation goals; contribution to competitive positioning; support for long-term vision | *"Aligns with True's 5G digital transformation roadmap"*, *"Required for regulatory compliance with NBTC mandate"* |
| **Financial Value / ROI** | 20% | Quantified cost savings or revenue generation; efficiency gains expressed in hours or FTEs; budget size relative to the benefit; expected payback period | *"Reduces manual processing from 8 hours to 30 minutes"*, *"Estimated annual saving of ฿12M"* |
| **Risk Impact** | 20% | Business risk if the demand is **not** addressed; compliance and regulatory exposure; security vulnerabilities; operational continuity risk; penalty risk | *"Current process creates PDPA data exposure"*, *"Non-compliance risks ฿5M regulatory fine"* |
| **Urgency** | 15% | Regulatory or contractual deadlines; competitive pressure; dependency by other projects; time-sensitive business opportunity | *"Must comply by Q4 2026 regulatory deadline"*, *"3 other projects blocked pending this delivery"* |
| **Resource Feasibility** | 10% | Availability of skilled staff; vendor readiness; level of effort relative to team capacity; number of competing priorities | *"Existing Azure DevOps team has bandwidth"*, *"Off-the-shelf solution available, minimal build required"* |
| **Technical Feasibility** | 10% | Technical complexity and integration requirements; compatibility with existing infrastructure; technology readiness level; number of external dependencies | *"Standard REST API integration with existing SAP"*, *"No new infrastructure required"* |

#### Score Interpretation Guide

| Score Range | Meaning | Typical Submission Quality |
|---|---|---|
| **9 – 10** | Exceptional — very strong evidence across the dimension | Highly detailed submission with quantified metrics, named deadlines, and clear strategic links |
| **7 – 8** | Strong — clear evidence with minor gaps | Well-described problem and outcome with some quantification |
| **5 – 6** | Moderate — some evidence but unclear or unquantified | Generic description without specific numbers or deadlines |
| **3 – 4** | Weak — limited evidence, significant gaps | Minimal detail; problem statement is vague |
| **1 – 2** | Insufficient — no meaningful evidence for this dimension | Field left empty or contains placeholder text |

### How It Works

#### Step 1 — LLM Dimension Scoring
The full demand profile (title, description, department, business problem, expected outcome, budget, effort estimate, affected users) is sent to **GPT-4o** with a structured prompt. The model returns:
- A score from **1 to 10** for each of the six dimensions
- A 2–3 sentence rationale for each score
- A 3–4 sentence executive summary

#### Step 2 — Weighted DPI Calculation
The composite DPI score is calculated as:

$$
\text{DPI Score} = \left(\sum_{i=1}^{6} \text{Score}_i \times \text{Weight}_i\right) \times 10
$$

This converts the weighted average of 1–10 dimension scores to a **0–100 scale**.

#### Step 3 — Tier Classification
| Tier | DPI Range | Meaning |
|---|---|---|
| Tier 1 — Priority | 75 – 100 | High-value, strategically aligned demand |
| Tier 2 — Standard | 45 – 74 | Moderate value, plan for next cycle |
| Tier 3 — Deferred | 0 – 44 | Low priority, revisit or reject |

#### Step 4 — Recommended Action
| Action | DPI Threshold | Meaning |
|---|---|---|
| **Fast-track** | ≥ 85 | Immediate approval and resource allocation |
| **Approve** | ≥ 65 | Approve in the next planning cycle |
| **Defer** | ≥ 40 | Defer to the next review period |
| **Reject** | < 40 | Does not meet the minimum investment threshold |

### Output
| Field | Description |
|---|---|
| `dpi_score` | Composite score 0–100 |
| `dpi_category` | Tier 1 / Tier 2 / Tier 3 |
| `strategic_alignment` … `technical_feasibility` | Individual scores 1–10 |
| `*_rationale` fields | Per-dimension justification text |
| `suggested_action` | Fast-track / Approve / Defer / Reject |
| `suggested_action_rationale` | Human-readable explanation of the action |
| `agent_summary` | Executive summary for stakeholder briefing |

### Fallback Behaviour
If the Azure OpenAI API is unavailable, a **rule-based heuristic scorer** activates, using budget size, number of affected users, estimated effort, and project type to derive scores. All fallback scores are tagged for mandatory human review.

---

## Agent 3 — BRD Generator AI Agent

### Purpose
Automatically authors a complete, professional **Business Requirements Document (BRD)** for demands that have been scored and approved. This eliminates weeks of manual documentation effort, ensuring every BRD is consistently structured, rich in detail, and ready for stakeholder sign-off.

### Inputs
The agent receives the full demand profile **plus** the DPI scoring results, giving it the business context needed to write a document that is grounded in quantified priorities and strategic rationale.

### How It Works

A single structured prompt containing all demand fields and DPI scores is sent to **GPT-4o**, which is instructed to act as a *Senior Business Analyst*. The model returns a structured JSON object where each key is a BRD section and each value is fully formatted Markdown content.

### The 14 BRD Sections Generated

| # | Section | Content |
|---|---|---|
| 1 | **Executive Summary** | 2–3 paragraphs summarising the demand, business value, and strategic importance |
| 2 | **Business Objectives** | 4–6 SMART objectives the project will achieve |
| 3 | **Project Scope** | Detailed description of what IS included — features, processes, systems, user groups |
| 4 | **Out of Scope** | Explicit list of exclusions to manage stakeholder expectations |
| 5 | **Stakeholders** | Role, title, responsibility, and engagement level for each stakeholder |
| 6 | **Functional Requirements** | 8–12 numbered requirements in FR-XXX format |
| 7 | **Non-Functional Requirements** | Performance, security, availability, scalability, and usability requirements |
| 8 | **Business Rules** | Policies, constraints, and rules governing system behaviour |
| 9 | **Assumptions & Constraints** | Technical, budget, timeline, and regulatory constraints |
| 10 | **Risks & Mitigation Strategies** | Risk matrix with Probability, Impact, and Mitigation per risk |
| 11 | **Success Metrics & KPIs** | Measurable KPIs with baseline, target, and measurement method |
| 12 | **Implementation Timeline** | Phased plan with milestones and key deliverables |
| 13 | **Budget Estimate** | Budget breakdown by phase and category |
| 14 | **Approvals & Sign-off** | Approval workflow with roles for IT Head, Business Owner, PMO, and Finance |

### BRD Lifecycle & Status Management
Once generated, a BRD is assigned a unique ID (e.g., `BRD-001`) and moves through a managed status workflow:

```
Draft  →  Under Review  →  Approved
                        →  Rejected (returned for revision)
```

Users can regenerate a BRD at any time to incorporate updated requirements or revised DPI scores. All versions are retained.

### Export
Every BRD can be exported as a **Markdown (.md) file**, which can be converted to Word or PDF using standard tools. The exported file includes the BRD ID, demand ID, department, version, status, and all 14 sections.

### Fallback Behaviour
If the Azure OpenAI API is unavailable, a **template-based fallback** generates a structured BRD populated with the demand's metadata. Fallback BRDs are clearly marked and flagged for analyst review and enrichment.

---

## End-to-End Workflow Summary

```
1. Business user submits IT demand via the Demand Intake form
         ↓
2. De-Duplication Agent runs automatically:
   • Embeds the demand text
   • Scans all existing demands for similarity
   • GPT-4o analysis flags duplicates or clears the demand
         ↓
3. Unique demands proceed to DPI Scoring Agent:
   • GPT-4o scores 6 strategic dimensions (1–10 each)
   • Weighted DPI score (0–100) calculated
   • Tier and recommended action assigned
         ↓
4. Scored demands are reviewed by IT leadership
   • Fast-track / Approve / Defer / Reject
         ↓
5. Approved demands enter BRD Generator Agent:
   • GPT-4o generates all 14 BRD sections
   • Document enters review workflow
   • Exported for stakeholder sign-off
```

---

## Technology Stack

| Component | Technology |
|---|---|
| AI Language Model | Azure OpenAI — GPT-4o |
| Text Embedding Model | Azure OpenAI — text-embedding-ada-002|
| Embedding Dimensions | 1,536 |
| Similarity Algorithm | Cosine Similarity |
| API Version | 2024-02-01 |
| Backend Framework | FastAPI (Python) |
| Database | SQLite (development) / upgradeable to Azure SQL |
| Frontend | React 18 + Vite + Tailwind CSS |

---

## Data Privacy & Security

- All demand data is processed within the **True Corporation Azure tenant**.
- Azure OpenAI endpoints are accessed over **HTTPS** with API key authentication.
- No demand data is sent to public OpenAI infrastructure.
- The database stores embeddings alongside demand records; no personally identifiable information beyond the requestor's name and email is captured.
- API keys are stored as **environment variables** and are never committed to source control.

---

*For technical integration queries, contact the ITDM platform team.*

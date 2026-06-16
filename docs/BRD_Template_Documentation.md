# BRD Template Documentation

**Platform:** IT Demand Management (ITDM) — AI-Assisted Workflow  
**Component:** Agent 3 — BRD Generator  
**Source File:** `backend/app/agents/brd_generator_agent.py`  
**Version:** 2.0  
**Date:** June 2026

---

## Overview

The BRD Generator Agent produces a **14-section Business Requirements Document** for every IT demand that has been scored through the Demand Prioritisation Index (DPI). The agent operates in two modes:

| Mode | Trigger | Description |
|------|---------|-------------|
| **AI-Generated** | Azure OpenAI (GPT-4o) available | LLM generates all sections from demand data + domain context |
| **Template Fallback** | LLM unavailable / API error | Pre-built domain-aware Python template produces the BRD |

Both modes produce output in an identical 14-key JSON structure, rendered as Markdown in the frontend.

---

## Generation Flow

```
[Demand record + DPI Score]
        │
        ▼
  _is_telecom_demand()
  ┌────────────────────┐
  │  Keyword scan on   │
  │  title, description│
  │  department,       │     YES → Inject TELECOM_BRD_EXAMPLES
  │  business_problem  │           into LLM prompt
  └────────────────────┘     NO  → Generic IT prompt
        │
        ▼
  generate_brd()  ──► Azure OpenAI GPT-4o (temperature=0.3, max_tokens=4096)
        │                    │
        │              LLM Error / Timeout
        │                    │
        └────────────────────┼──► _template_brd()
                             │         │
                             ▼         ▼
                       JSON (14 keys, each value = Markdown string)
                             │
                             ▼
                    Stored in BRD table → Rendered in frontend
```

---

## Domain Detection — `_is_telecom_demand()`

Before generating a BRD, the agent checks whether the demand belongs to the **Telecom/Telco domain** by scanning the combined text of title, description, department, and business problem against a keyword set.

**Telecom keywords detected:**

| Category | Keywords |
|----------|---------|
| Technology | `5g`, `4g`, `lte`, `ran`, `noc`, `bss`, `oss`, `ims`, `voip` |
| Products | `esim`, `sim`, `roaming`, `number portability`, `broadband`, `fixed line`, `mobile` |
| Operations | `billing`, `subscriber`, `churn`, `charging`, `mediation`, `provisioning` |
| Infrastructure | `network inventory`, `network operations`, `tower`, `fibre`, `spectrum`, `nms`, `enm` |
| Business | `revenue assurance`, `fraud management`, `interconnect`, `mvno`, `telecom`, `telco`, `carrier` |
| Departments | `network`, `noc`, `engineering` (department field only) |

When detected, the LLM prompt is enriched with:
- Three full telecom BRD examples (NOC automation, BSS billing, churn prediction)
- Telecom terminology glossary (BSS, OSS, CDR, OCS, PCRF, ARPU, MTTR, eSIM, etc.)
- Regulatory context (GDPR, TRAI, Ofcom, FCC, ITU-T, ETSI, 3GPP, GSMA)
- Standard telecom stakeholder patterns (Revenue Assurance, Regulatory Affairs, NOC Director)

---

## BRD Structure — 14 Sections

Every generated BRD contains the following sections in order:

| # | Section Key | Section Title | Description |
|---|------------|---------------|-------------|
| 1 | `executive_summary` | Executive Summary | 2–3 paragraphs: demand context, DPI score, business value, strategic importance |
| 2 | `business_objectives` | Business Objectives | 4–6 SMART objectives the project must achieve |
| 3 | `project_scope` | Project Scope (In Scope) | Detailed list of what IS included — features, integrations, testing, training, hypercare |
| 4 | `out_of_scope` | Out of Scope | Explicit list of exclusions to prevent scope creep |
| 5 | `stakeholders` | Stakeholders | Table: Role \| Title \| Responsibility \| Engagement Frequency |
| 6 | `functional_requirements` | Functional Requirements | 8–12 numbered FRs in `FR-XXX` format (or `FR-T-XXX` for Telecom) using SHALL language |
| 7 | `non_functional_requirements` | Non-Functional Requirements | Performance, Availability, Security, Scalability, Usability, Disaster Recovery |
| 8 | `business_rules` | Business Rules | Governing policies, data handling rules, approval thresholds, compliance constraints |
| 9 | `assumptions_constraints` | Assumptions & Constraints | Two subsections: project assumptions + hard constraints (budget, timeline, stack, resource) |
| 10 | `risks_mitigation` | Risks & Mitigation Strategies | Risk matrix table: Risk \| Probability \| Impact \| Mitigation Strategy |
| 11 | `success_metrics` | Success Metrics & KPIs | KPI table: Metric \| Baseline \| Target \| Measurement Method |
| 12 | `implementation_timeline` | Implementation Timeline | 7-phase delivery plan with durations and key deliverables |
| 13 | `budget_estimate` | Budget Estimate | Cost breakdown table by category with % of total; 10% contingency reserve |
| 14 | `approvals` | Approvals & Sign-off | Sign-off table with 7 approver roles (Business Owner, IT Head, PMO, Finance, Security, CIO) |

---

## Section Detail

### 1. Executive Summary

**Content:**
- Introduction to the demand and requesting department
- DPI score and category (e.g., High Priority, Strategic)
- Approved budget and estimated effort
- Verbatim business problem (up to 300 characters) from the demand record
- Verbatim expected outcome (up to 300 characters)
- Closing statement on the document's purpose

**Key inputs used:** `title`, `department`, `dpi_score`, `dpi_category`, `estimated_budget`, `estimated_effort_days`, `business_problem`, `expected_outcome`

---

### 2. Business Objectives

**Content:** Six SMART objectives covering:

1. Primary objective — resolving the stated business problem
2. Operational efficiency — measurable improvement in the requesting department
3. Financial return — positive ROI within 18 months
4. User experience — satisfaction score ≥ 80% within 6 months
5. Strategic alignment — advancing the digital transformation roadmap
6. Compliance & risk reduction — meeting regulatory and security standards

**Key inputs used:** `title`, `department`, `business_problem`, `affected_users`

---

### 3. Project Scope (In Scope)

**Standard inclusions for all demands:**
- Solution design, build, test, and deployment
- System integrations with existing department platforms
- RBAC and SSO/IAM user provisioning
- Full test cycle: Unit Testing → SIT → UAT
- Operational dashboards and data export
- End-user training programme (instructor-led + self-paced)
- Technical documentation (solution design, runbooks, user guides)
- 90-day post-deployment hypercare support
- Data migration within agreed scope/date range

**Key inputs used:** `demand_id`, `description`, `department`

---

### 4. Out of Scope

**Standard exclusions for all demands:**
- Historical data migration beyond agreed cutover date
- Changes to third-party vendor systems not owned by the project
- Hardware procurement (unless budget-approved)
- BAU support after 90-day warranty period
- Post-scope-freeze feature development (captured as Phase 2 demand)
- Business process redesign outside workflow boundaries
- Training for departments not in the stakeholder register

---

### 5. Stakeholders

**Generic IT template (6 rows):**

| Role | Engagement |
|------|------------|
| Executive Sponsor (Department Head) | Monthly |
| Business Owner (Requestor) | Weekly |
| Solution Architect | Weekly |
| IT Project Manager | Weekly |
| Security Architect | Bi-weekly |
| End Users | As needed |

**Telecom template (10 rows — adds):**

| Additional Role | Engagement |
|----------------|------------|
| CTO (Executive Sponsor) | Monthly |
| Principal Architect – BSS/OSS | Weekly |
| Director, Network Operations | Bi-weekly |
| Head of Revenue Assurance | Bi-weekly |
| Head of Regulatory Compliance | Monthly |
| Director, Customer Experience | Bi-weekly |
| Vendor/SI Partner Lead | Weekly |

---

### 6. Functional Requirements

Requirements use the **SHALL** language convention and are numbered sequentially.

**Requirement prefix by domain:**

| Domain | Prefix | Example |
|--------|--------|---------|
| Generic IT | `FR` | `FR-001`, `FR-002`, … |
| Telecom / Telco | `FR-T` | `FR-T-001`, `FR-T-002`, … |

**Generic IT — 12 standard requirements:**

| ID | Requirement Summary |
|----|---------------------|
| FR-001 | Submit, track, and manage requests via web interface (desktop + mobile) |
| FR-002 | RBAC with 4 minimum roles: Administrator, Approver, Requestor, Read-Only Viewer |
| FR-003 | Automated email + in-app notifications for submission, approval, rejection, SLA breach |
| FR-004 | Immutable audit trail — all data changes and user actions with timestamp + identity |
| FR-005 | Data export in CSV, Excel, and PDF formats |
| FR-006 | RESTful API integrations with enterprise systems (OpenAPI 3.0 spec) |
| FR-007 | Configurable real-time dashboard with KPI visualisations |
| FR-008 | Responsive UI on desktop/tablet/mobile — WCAG 2.1 AA accessibility |
| FR-009 | SSO/IAM integration (Azure AD / Active Directory) |
| FR-010 | Configurable workflow rules: approval chains, SLA thresholds, escalation paths |
| FR-011 | Full-text search returning results within 2 seconds across up to 1 million records |
| FR-012 | Bulk data import via CSV/Excel templates with pre-commit validation feedback |

**Telecom — 12 domain-specific requirements:**

| ID | Requirement Summary |
|----|---------------------|
| FR-T-001 | OSS/BSS integration via REST/SOAP/gRPC — TM Forum Open API standards |
| FR-T-002 | Real-time CDR ingestion and processing — end-to-end latency < 500 ms |
| FR-T-003 | RBAC with MFA for all administrative and operational accounts |
| FR-T-004 | Real-time operational dashboard — MTTR, availability %, automation rate, subscriber counts |
| FR-T-005 | Automated SLA breach alerts within 60 seconds of threshold crossing |
| FR-T-006 | Immutable audit trail of all transactions, config changes, and automated actions |
| FR-T-007 | Data export in CSV, JSON, PDF for regulatory reporting and analytics |
| FR-T-008 | Enterprise IAM/SSO integration (Active Directory / Azure AD) |
| FR-T-009 | Subscriber/entity search — results within 2 seconds across full dataset |
| FR-T-010 | Horizontal Kubernetes scale-out — support 2× peak load without interruption |
| FR-T-011 | GDPR compliance — subscriber PII masked in non-prod; purged per retention policy |
| FR-T-012 | Downstream API consumers (CRM, DWH, regulatory tools) — OpenAPI 3.0 specifications |

---

### 7. Non-Functional Requirements

**Generic IT profile:**

| Attribute | Requirement |
|-----------|-------------|
| Performance | Response time < 3 s (95th percentile normal); < 5 s peak |
| Availability | 99.5% during business hours (Mon–Fri, 08:00–20:00) |
| Security | RBAC, AES-256 encryption at rest, TLS 1.3 in transit, MFA for privileged accounts, OWASP Top 10 addressed |
| Scalability | 2× current user load without degradation; cloud-native auto-scaling |
| Usability | SUS score ≥ 75; WCAG 2.1 AA |
| Disaster Recovery | RPO ≤ 4 hours; RTO ≤ 8 hours; daily backups retained 30 days |

**Telecom profile:**

| Attribute | Requirement |
|-----------|-------------|
| Performance | Alarm/event ingestion latency < 500 ms at peak; billing throughput ≥ 10,000 TPS scalable to 50,000 TPS |
| Availability | 99.999% (Five-Nines) for network-critical components; 99.99% for BSS/customer-facing; ≤ 4 hours planned maintenance per quarter |
| Security | mTLS for all OSS/BSS APIs; RBAC + MFA; AES-256 at rest; TLS 1.3 in transit; ETSI TS 101 671 Lawful Intercept compliance |
| Scalability | Kubernetes horizontal scale-out — 2× current subscriber/element count; auto-scale at 70% resource utilisation |
| Compliance | GDPR subscriber data retention ≤ 7 years; CDR available for regulatory audit within 24 hours; billing accuracy SLA ≥ 99.99% |
| Interoperability | TM Forum Open APIs (TMF620, TMF632, TMF679); 3GPP Gy/Ro/Gx charging interface compliance |

---

### 8. Business Rules

**Generic IT — 6 rules:**

| Rule | Description |
|------|-------------|
| BR-01 | All requests must be approved by department head before processing |
| BR-02 | Demands/transactions exceeding $500K require ITSC committee approval |
| BR-03 | Data retention: 7 years financial records; 3 years operational data |
| BR-04 | System access revoked within 24 hours of employee departure or role change |
| BR-05 | Approver notifications sent within 15 minutes of pending SLA breach |
| BR-06 | All configuration changes logged with timestamp, actor identity, before/after state |

**Telecom — 7 rules:**

| Rule | Description |
|------|-------------|
| BR-01 | CDRs/network events processed within 15 minutes of generation; unprocessed records raise P2 alert |
| BR-02 | Prepaid OCS/Gy credit-limit enforcement within 100 ms to prevent negative-balance fraud |
| BR-03 | Disputed invoices placed on billing hold within 4 business hours; no dunning during active dispute |
| BR-04 | Subscriber PII (MSISDN, IMSI, name, address) masked in non-prod; not exported outside data-sovereignty region |
| BR-05 | NOC/OSS operator access revoked within 2 hours of deactivation; privileged accounts require quarterly re-certification |
| BR-06 | Automated remediation on live network elements: dual-approval for P1; single-approval for P2/P3 runbooks |
| BR-07 | Regulatory reports submitted within statutory deadline; late submissions trigger executive escalation workflow |

---

### 9. Assumptions & Constraints

**Assumptions (all domains):**
- Department SMEs available for requirements workshops and UAT
- Approved budget available without re-approval during the project
- Existing infrastructure sufficient; upgrades raised as separate work orders
- Stakeholder reviews completed within 5 business days per cycle
- Third-party API/integration endpoints available in dev/staging before integration sprint

**Constraints (all domains):**

| Constraint | Detail |
|------------|--------|
| Timeline | Must complete within `estimated_effort_days` working days from approved start |
| Budget | Hard cap at `estimated_budget`; any overage requires CCB approval |
| Security & Compliance | EY/enterprise security standards; GDPR; applicable industry regulations |
| Technology Stack | Must align with approved enterprise stack; deviations require ARB approval |
| Resource | Named project team dedicated ≥ 80% during active phases |

---

### 10. Risks & Mitigation Strategies

**Generic IT — 6-row risk matrix:**

| Risk | Probability | Impact |
|------|-------------|--------|
| Scope creep | Medium | High |
| Resource unavailability (key SMEs) | Medium | High |
| Integration complexity with legacy systems | Low | High |
| User adoption resistance | Medium | Medium |
| Data quality issues during migration | Medium | High |
| Security vulnerabilities | Low | Critical |

**Telecom — 7-row risk matrix (adds):**

| Risk | Probability | Impact |
|------|-------------|--------|
| Live network impact during integration | Medium | Critical |
| CDR/subscriber data migration corruption | Medium | High |
| Telecom regulatory non-compliance | Low | Critical |
| OSS/BSS vendor integration complexity | High | High |
| Subscriber experience degradation during cutover | Medium | High |
| Scope creep from network team change requests | High | Medium |
| Key personnel attrition (specialised telecom skills) | Medium | Medium |

---

### 11. Success Metrics & KPIs

**Generic IT — 6 KPIs:**

| KPI | Target |
|-----|--------|
| Process efficiency (cycle time) | ≥ 30% reduction |
| User satisfaction (NPS) | NPS ≥ 40 |
| Error / rework rate | ≥ 50% reduction |
| Task completion time | ≥ 25% improvement |
| System adoption rate | ≥ 85% within 6 months |
| Cost savings delivered | Per approved business case |

**Telecom — 9 KPIs:**

| KPI | Target |
|-----|--------|
| MTTR (Mean Time To Restore) | ≤ 45 minutes |
| Network / Service Availability | 99.999% (Five-Nines) |
| Automation Rate (L1 incidents) | ≥ 65% |
| Billing Accuracy SLA | ≥ 99.99% |
| Subscriber Churn Rate | Reduced by ≥ 20% |
| Digital Self-Service Rate | ≥ 70% of interactions |
| Digital NPS | ≥ +30 points improvement |
| ARPU Impact | ≥ +5% uplift |
| Opex Reduction | Per approved business case |

---

### 12. Implementation Timeline

Seven-phase delivery model applied to all demands. Sprint durations scale with `estimated_effort_days`:

| Phase | Fixed Duration | Key Deliverables |
|-------|---------------|-----------------|
| Phase 1: Discovery & Requirements | 2–3 weeks | Stakeholder workshops, detailed requirements, architecture decision records, project charter sign-off |
| Phase 2: Solution Design | 2–3 weeks | Solution architecture, UI/UX design, data model, integration design, security review |
| Phase 3: Development – Sprint 1 | `max(3, effort ÷ 25)` weeks | Core platform build, unit testing, CI/CD pipeline setup |
| Phase 4: Development – Sprint 2 | `max(3, effort ÷ 25)` weeks | Integration development, API connections, secondary features |
| Phase 5: Testing (SIT & UAT) | 2–3 weeks | System integration testing, performance testing, UAT with business stakeholders |
| Phase 6: Go-Live Preparation | 1 week | Production deployment, data migration, go/no-go decision, cutover execution |
| Phase 7: Hypercare & Stabilisation | 4 weeks | 24/7 hypercare, defect resolution, performance optimisation, BAU handover |

**Total duration formula:** `max(12, effort_days ÷ 5)` weeks

---

### 13. Budget Estimate

Standard 7-category breakdown applied to all demands:

| Category | Allocation | Percentage |
|----------|------------|------------|
| Solution Design & Architecture | 10% of budget | 10% |
| Software Development | 40% of budget | 40% |
| Infrastructure & Cloud | 12% of budget | 12% |
| System Integration & Testing | 13% of budget | 13% |
| Project Management & Governance | 8% of budget | 8% |
| Training & Change Management | 7% of budget | 7% |
| Contingency Reserve | 10% of budget | 10% |
| **Total** | **100%** | **100%** |

> Contingency is held in reserve and released only with Change Control Board approval.

---

### 14. Approvals & Sign-off

Seven approver roles required for all BRDs:

| Role | Notes |
|------|-------|
| Business Owner / Requestor | Primary demand submitter |
| Department Head / Sponsor | Budget authority |
| IT Head / CTO | Technology governance |
| PMO Lead | Delivery governance |
| Finance Controller | Budget confirmation |
| Security & Compliance | Security sign-off |
| CIO / CITO | Final executive approval |

---

## LLM Configuration

| Parameter | Value |
|-----------|-------|
| Model | Azure OpenAI GPT-4o (`AZURE_OPENAI_DEPLOYMENT_NAME`) |
| Temperature | `0.3` (low randomness — formal, consistent output) |
| Max Tokens | `4096` |
| Response Format | `json_object` (structured JSON output enforced) |
| System Prompt | "You are a senior Business Analyst generating professional IT Business Requirements Documents. Write in a formal, precise, and comprehensive style. Always respond with valid JSON only." |

---

## Telecom Domain Reference Examples (LLM Prompt Injection)

When a telecom demand is detected, three reference examples are injected into the LLM prompt to calibrate output quality and terminology:

### Example A — 5G NOC Automation Platform

Demonstrates:
- OSS integration FRs (Ericsson ENM, Nokia NetAct, SNMP/REST)
- MTTR / automation rate / Five-Nines KPI table
- Telecom NFRs (50,000 events/second, mTLS, ITU-T M.3400, ETSI TS 28.552)
- NOC-specific stakeholder table

### Example B — BSS Convergent Billing Modernisation

Demonstrates:
- Telecom business objectives with revenue leakage and TPS targets
- Full stakeholder table (CTO, VP Revenue Management, Head Regulatory Affairs, Amdocs SI Lead)
- CDR/OCS/PCRF-specific business rules
- Telecom risk matrix (dual-run parallel billing, Gy/Ro integration, regulatory audit)

### Example C — AI Churn Prediction & Retention Platform

Demonstrates:
- Kafka event stream + Feature Store API FRs
- A/B experiment capability requirement
- ARPU / churn rate / campaign conversion KPI table
- Real-time scoring latency requirements (<2 minutes p99)

---

## Fallback Template vs AI Generation Comparison

| Aspect | AI-Generated (GPT-4o) | Template Fallback |
|--------|-----------------------|-------------------|
| Content specificity | Highly specific to the demand's exact context | Populated with demand field values; some generic placeholders |
| Telecom awareness | Full — uses injected examples + explicit instructions | Full — separate `if is_telecom` code path |
| Functional requirements | 8–12 demand-specific FRs | 12 standard FRs from domain template |
| Section length | Variable; typically more detailed | Fixed length per template |
| Business rules | Demand-specific derived by LLM | 6 (generic) or 7 (telecom) standard rules |
| Risk identification | Context-aware risks identified by LLM | Pre-defined risk register by domain |
| Generation speed | 5–15 seconds (API dependent) | < 1 second (local computation) |
| Offline capability | No — requires Azure OpenAI | Yes — no external API calls |

---

## BRD Lifecycle & Status

Once generated, a BRD can move through the following status transitions:

```
Generated → Under Review → Approved
                        └→ Revision Requested
```

| Status | Description |
|--------|-------------|
| `Generated` | BRD auto-created by the agent; awaiting stakeholder review |
| `Under Review` | Shared with stakeholders; review in progress |
| `Approved` | All sign-offs obtained; project can proceed to initiation |
| `Revision Requested` | Stakeholders requested changes; demand returns to BRD generation |

BRD version is tracked in the database (`version` field). Each regeneration increments the version number.

---

## Data Sources Used in Generation

| Field | Source | Used In |
|-------|--------|---------|
| `demand_id` | Demand record | Executive Summary, Project Scope |
| `title` | Demand record | All sections |
| `description` | Demand record | Project Scope, Executive Summary |
| `department` | Demand record | All sections |
| `business_unit` | Demand record | Stakeholders |
| `requestor_name` | Demand record | Stakeholders |
| `project_type` | Demand record | LLM context |
| `business_problem` | Demand record | Executive Summary, Business Objectives |
| `expected_outcome` | Demand record | Executive Summary |
| `estimated_budget` | Demand record | Budget Estimate, Assumptions & Constraints |
| `estimated_effort_days` | Demand record | Timeline, Assumptions & Constraints |
| `affected_users` | Demand record | Business Objectives, Stakeholders |
| `expected_start_date` | Demand record | Timeline |
| `expected_completion_date` | Demand record | Timeline |
| `dpi_score` | DPI Score record | Executive Summary |
| `dpi_category` | DPI Score record | LLM context |
| `strategic_alignment` | DPI Score record | LLM context |
| `financial_value` | DPI Score record | LLM context |
| `risk_impact` | DPI Score record | LLM context |
| `urgency` | DPI Score record | LLM context |
| `resource_feasibility` | DPI Score record | LLM context |
| `technical_feasibility` | DPI Score record | LLM context |
| `suggested_action` | DPI Score record | LLM context |
| `agent_summary` | DPI Score record | LLM context |

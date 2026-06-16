"""
BRD Generator AI Agent
Generates a comprehensive Business Requirements Document (BRD) for approved/prioritized IT demands.
Produces structured, professional-grade BRD with all standard sections.

Telecom domain coverage:
  BSS/OSS modernisation, 5G NOC automation, churn prediction, eSIM/digital channels,
  network inventory, convergent billing, revenue assurance, number portability, RAN/Core/Transport.
"""
import json
import os
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()

# ─── Telecom domain keyword sets ──────────────────────────────────────────────
_TELECOM_TITLE_KEYWORDS = {
    "5g", "4g", "lte", "ran", "noc", "bss", "oss", "billing", "subscriber",
    "churn", "esim", "sim", "number portability", "roaming", "voip", "ims",
    "network inventory", "network operations", "telecom", "telco", "carrier",
    "revenue assurance", "fraud management", "pcrf", "charging", "mediation",
    "provisioning", "interconnect", "mvno", "spectrum", "tower", "fibre",
    "broadband", "fixed line", "mobile", "data centre", "nms", "enm",
}
_TELECOM_DEPT_KEYWORDS = {"network", "telecom", "noc", "engineering"}

# ─── Telecom-specific BRD examples injected into the LLM prompt ───────────────
TELECOM_BRD_EXAMPLES = """
────────────────────────────────────────────────────────────────────────────────
TELECOM DOMAIN REFERENCE EXAMPLES (use these patterns when the demand relates
to a Telecom / Telco context — BSS, OSS, 5G, network, subscribers, billing, etc.)
────────────────────────────────────────────────────────────────────────────────

EXAMPLE A — 5G NOC Automation Platform
───────────────────────────────────────
Executive Summary (excerpt):
  The 5G Network Operations Centre (NOC) Automation Platform will transform network
  operations from a reactive, labour-intensive model to a proactive, AI-driven
  autonomous operations model. By integrating machine-learning-based anomaly detection
  with the existing OSS stack (Ericsson ENM / Nokia NetAct), the platform will
  auto-resolve 65% of Level-1 network incidents, reducing Mean Time To Restore (MTTR)
  from the current 4.2 hours to an industry-benchmark 45 minutes. The initiative
  directly supports the organisation's 5G monetisation roadmap and the Three-Nines
  (99.9%) to Five-Nines (99.999%) network availability uplift programme.

Functional Requirements (excerpt):
  FR-T-001: The system SHALL integrate with Ericsson ENM and Nokia NetAct via REST/SNMP
            APIs to ingest real-time alarm streams from 120,000+ network elements.
  FR-T-002: The system SHALL apply ML anomaly detection models to classify alarms into
            P1/P2/P3/P4 severity tiers with a false-positive rate <5%.
  FR-T-003: The system SHALL execute pre-approved remediation runbooks automatically
            for classified alarm types without human intervention (auto-heal).
  FR-T-004: The system SHALL generate an RCA (Root Cause Analysis) ticket in ServiceNow
            within 90 seconds of P1 alarm detection.
  FR-T-005: The system SHALL provide a unified NOC dashboard with real-time KPI views:
            MTTR, MTTD, Availability %, Active Alarms by Domain, and Automation Rate.
  FR-T-006: The system SHALL support geo-spatial network topology visualisation on GIS
            maps with drill-down to individual cell site level.
  FR-T-007: The system SHALL maintain a full audit trail of all automated actions with
            rollback capability for any automated remediation step.

Non-Functional Requirements (excerpt):
  Performance  : Alarm ingestion latency <500 ms end-to-end at 50,000 events/second peak.
  Availability : 99.999% uptime — platform must never be the single point of failure for NOC.
  Security     : RBAC with MFA; all API calls mutually authenticated via mTLS certificates.
  Scalability  : Horizontal scale-out to support 300,000 network elements within 24 months.
  Compliance   : Meets ITU-T M.3400 TMN management standards and ETSI TS 28.552 KPIs.

KPIs & Success Metrics:
  | KPI                        | Baseline   | Target (12 months) | Measurement Source   |
  |----------------------------|------------|---------------------|----------------------|
  | MTTR (all incidents)       | 4.2 hours  | ≤ 45 minutes        | ServiceNow tickets   |
  | L1 Automation Rate         | 0%         | ≥ 65%               | NOC platform reports |
  | Network Availability       | 99.90%     | 99.999% (5-Nines)   | OSS KPI engine       |
  | False-Positive Alarm Rate  | N/A        | < 5%                | Platform audit logs  |
  | NOC Opex Reduction         | Baseline   | $12M annually       | Finance reporting    |

────────────────────────────────────────────────────────────────────────────────

EXAMPLE B — BSS Convergent Billing Modernisation
─────────────────────────────────────────────────
Business Objectives:
  1. Enable real-time convergent billing for 5G network-slicing, IoT micro-transaction,
     and B2B enterprise service models that the legacy Kenan/Arbor system cannot support.
  2. Achieve 99.99% billing accuracy SLA and eliminate $45M annual revenue leakage from
     billing errors and unmediated usage records.
  3. Reduce bill production cycle from 3 days to 4 hours for 28M subscribers.
  4. Achieve processing throughput of 50,000 TPS to handle 5G and IoT peak loads.
  5. Decommission legacy billing platform within 30 months, reducing annual licence and
     infrastructure costs by $8.2M.

Stakeholders:
  | Role                        | Title                          | Responsibility                              | Engagement |
  |-----------------------------|--------------------------------|---------------------------------------------|------------|
  | Executive Sponsor           | Chief Technology Officer (CTO) | Programme funding, executive escalation     | Monthly    |
  | Business Owner              | VP, Revenue Management         | BSS requirements sign-off, UAT approval     | Weekly     |
  | Solution Architect          | Principal Architect – BSS/OSS  | Architecture decisions, vendor governance   | Weekly     |
  | Network / OSS Lead          | Director, OSS Engineering      | Mediation, provisioning integration         | Bi-weekly  |
  | Finance Controller          | Head of Revenue Assurance      | Revenue leakage metrics, billing accuracy   | Bi-weekly  |
  | Regulatory Affairs          | Head of Regulatory Compliance  | Telecom billing regulations (TRAI/FCC/Ofcom)| Monthly    |
  | Channel Operations          | Director, Digital Channels     | Self-service billing portal integration     | Bi-weekly  |
  | Vendor Partner              | Amdocs Delivery Lead           | Platform delivery, integration              | Weekly     |

Business Rules:
  BR-01: All billable CDRs (Call Detail Records) must be mediated and rated within 15 minutes
         of network event generation; unmediated records must raise P2 alerts.
  BR-02: Disputed invoices must be placed on hold within the billing system within 4 business
         hours of customer dispute registration, with no dunning actions during dispute review.
  BR-03: Prepaid subscriber real-time charging (OCS/Gy interface) must enforce credit limits
         within 100 ms to prevent negative balance fraud.
  BR-04: All pricing plans must maintain a full version history and support backdating up to
         90 days for dispute resolution and regulatory audit.
  BR-05: Subscriber personal data in billing records must comply with GDPR Article 5 (data
         minimisation) and be retained for no longer than 7 years per telecom regulations.

Risks & Mitigation:
  | Risk                                 | Probability | Impact   | Mitigation Strategy                                       |
  |--------------------------------------|-------------|----------|-----------------------------------------------------------|
  | CDR data migration corruption        | Medium      | Critical | Dual-run parallel billing for 3 months; automated rec     |
  | 5G charging interface integration    | High        | High     | Early Gy/Ro lab integration sprint in Phase 1             |
  | Subscriber experience during cutover | Medium      | High     | Phased migration by market segment; rollback plan         |
  | Regulatory billing audit failure     | Low         | Critical | Engage Regulatory Affairs from Day 1; pre-audit in Phase 3|
  | Key vendor resource attrition        | Medium      | Medium   | Named resource commitments in contract; backup SME pool   |

────────────────────────────────────────────────────────────────────────────────

EXAMPLE C — AI Churn Prediction & Retention Platform
──────────────────────────────────────────────────────
Functional Requirements (excerpt):
  FR-T-001: The system SHALL ingest 360° subscriber data (usage, billing history, network
            quality index, CRM interactions, device type) via real-time Kafka event streams
            and batch ETL from the data warehouse.
  FR-T-002: The system SHALL generate a churn propensity score (0–100) for each subscriber
            with a model refresh latency of <2 minutes from latest event ingestion.
  FR-T-003: The system SHALL segment at-risk subscribers into risk tiers (Critical >80,
            High 60–80, Medium 40–60) and map each tier to a pre-approved retention offer
            catalogue maintained in the CRM.
  FR-T-004: The system SHALL trigger personalised retention campaigns in Salesforce Marketing
            Cloud via REST API within 15 minutes of a subscriber crossing a risk threshold.
  FR-T-005: The system SHALL provide a closed-loop effectiveness dashboard measuring offer
            acceptance rate, 90-day post-offer churn delta, and revenue saved per campaign.
  FR-T-006: The system SHALL allow the Retention team to run A/B offer experiments with
            statistically significant test/control group assignment.
  FR-T-007: The system SHALL expose a Feature Store API so that churn model features can
            be reused by other ML use cases (ARPU uplift, product recommendation).

Success Metrics & KPIs:
  | KPI                              | Baseline    | Target (12 months) | Measurement            |
  |----------------------------------|-------------|---------------------|------------------------|
  | Annual Voluntary Churn Rate      | 2.8%        | ≤ 1.8%              | CRM subscriber reports |
  | Retention Campaign Conversion    | 3.2%        | ≥ 15%               | Campaign analytics     |
  | Churn Model Precision (top decile)| N/A        | ≥ 70%               | Model evaluation suite |
  | ARR Protected (churners saved)   | $0          | $114M               | Finance / BI reporting |
  | Score Latency (p99)              | N/A         | < 2 minutes         | Platform monitoring    |
  | ARPU Uplift from Retention Offers| Baseline    | +8%                 | Revenue analytics      |

────────────────────────────────────────────────────────────────────────────────

TELECOM DOMAIN: KEY TERMINOLOGY & CONCEPTS
  BSS   — Business Support Systems (billing, CRM, order management, revenue assurance)
  OSS   — Operations Support Systems (network management, provisioning, inventory, assurance)
  NOC   — Network Operations Centre (real-time network monitoring and incident management)
  RAN   — Radio Access Network (base stations, antennas — 4G eNB / 5G gNB)
  Core  — Packet Core network (EPC for 4G, 5G SA/NSA Core)
  MTTR  — Mean Time To Restore (key NOC performance metric)
  MTTD  — Mean Time To Detect (alarm detection speed metric)
  CDR   — Call Detail Record (raw usage record generated by network elements)
  OCS   — Online Charging System (real-time prepaid charging — Gy/Ro interface)
  PCRF  — Policy and Charging Rules Function (data policy enforcement)
  ARPU  — Average Revenue Per User (key telecom financial KPI)
  MNP   — Mobile Number Portability (regulatory requirement to port numbers)
  eSIM  — Embedded SIM (GSMA SGP.22 RSP standard for remote SIM provisioning)
  MVNO  — Mobile Virtual Network Operator (runs on another carrier's network)
  NMS   — Network Management System (e.g., Ericsson ENM, Nokia NetAct, Huawei U2000)
  GIS   — Geographic Information System (map-based network asset visualisation)

TELECOM REGULATORY CONTEXT (include when relevant):
  - GDPR / Data Protection Act: Subscriber PII and CDR data privacy requirements
  - TRAI (India) / Ofcom (UK) / FCC (US): Service quality, billing accuracy, MNP regulations
  - ITU-T TMN (M.3000 series): Telecom network management standards
  - ETSI / 3GPP: 4G/5G technical standards for charging, policy, and network management
  - GSMA eSIM SGP.22: Remote SIM Provisioning standard for consumer eSIM
  - Lawful Intercept (CALEA / ETSI LI): Regulatory wiretap obligations on BSS/OSS systems

TELECOM STAKEHOLDER PATTERNS (add relevant roles to the Stakeholders table):
  - Chief Technology Officer (CTO) / Chief Network Officer (CNO) — Executive sponsor
  - VP / Director, Network Operations — NOC and field ops
  - VP / Director, Revenue Assurance — Billing accuracy and revenue leakage
  - Head of Regulatory & Government Affairs — Telecom regulatory compliance
  - Head of Digital Channels / CX — Customer self-service and digital NPS
  - OSS/BSS Architecture Lead — Technical design authority
  - Vendor/SI Partner Lead (e.g., Amdocs, Ericsson, Nokia, Huawei, TCS) — Delivery
  - Network Planning & Design — Capacity and topology planning
  - Field Operations Manager — Network maintenance and site access
────────────────────────────────────────────────────────────────────────────────
"""


BRD_SECTIONS = [
    "executive_summary",
    "business_objectives",
    "project_scope",
    "out_of_scope",
    "stakeholders",
    "functional_requirements",
    "non_functional_requirements",
    "business_rules",
    "assumptions_constraints",
    "risks_mitigation",
    "success_metrics",
    "implementation_timeline",
    "budget_estimate",
    "approvals",
]


def _is_telecom_demand(demand: dict) -> bool:
    """Return True when the demand appears to belong to the Telecom/Telco domain."""
    text = " ".join([
        demand.get("title", ""),
        demand.get("description", ""),
        demand.get("department", ""),
        demand.get("business_problem", ""),
    ]).lower()
    dept = demand.get("department", "").lower()
    if any(kw in dept for kw in _TELECOM_DEPT_KEYWORDS):
        return True
    return any(kw in text for kw in _TELECOM_TITLE_KEYWORDS)


class BRDGeneratorAgent:
    def __init__(self):
        self.client = AzureOpenAI(
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        )
        self.chat_model = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")

    def generate_brd(self, demand: dict, dpi_score: dict) -> dict:
        """Generate a full BRD using LLM based on demand and DPI score data."""

        dpi_summary = ""
        if dpi_score:
            dpi_summary = f"""
DPI SCORING RESULTS (Demand Prioritization Index):
- Overall DPI Score: {dpi_score.get('dpi_score', 'N/A')}/100
- Category: {dpi_score.get('dpi_category', 'N/A')}
- Strategic Alignment: {dpi_score.get('strategic_alignment', 'N/A')}/10
- Financial Value: {dpi_score.get('financial_value', 'N/A')}/10
- Risk Impact: {dpi_score.get('risk_impact', 'N/A')}/10
- Urgency: {dpi_score.get('urgency', 'N/A')}/10
- Resource Feasibility: {dpi_score.get('resource_feasibility', 'N/A')}/10
- Technical Feasibility: {dpi_score.get('technical_feasibility', 'N/A')}/10
- Recommended Action: {dpi_score.get('suggested_action', 'N/A')}
- Agent Summary: {dpi_score.get('agent_summary', 'N/A')}"""

        # Inject telecom domain examples when the demand is telecom-related
        domain_context = TELECOM_BRD_EXAMPLES if _is_telecom_demand(demand) else ""

        prompt = f"""You are a senior Business Analyst and IT Demand Management expert. Generate a comprehensive, professional Business Requirements Document (BRD) for the following IT demand.
{domain_context}
DEMAND INFORMATION:
Demand ID: {demand.get('demand_id', 'N/A')}
Title: {demand['title']}
Description: {demand['description']}
Requesting Department: {demand['department']}
Business Unit: {demand.get('business_unit', 'Not specified')}
Requestor: {demand['requestor_name']}
Project Type: {demand.get('project_type', 'Not specified')}
Business Problem: {demand.get('business_problem', 'Not specified')}
Expected Outcome: {demand.get('expected_outcome', 'Not specified')}
Estimated Budget: ${demand.get('estimated_budget', 0):,.0f}
Estimated Effort: {demand.get('estimated_effort_days', 'TBD')} days
Expected Start Date: {demand.get('expected_start_date', 'TBD')}
Expected Completion Date: {demand.get('expected_completion_date', 'TBD')}
Affected Users: {demand.get('affected_users', 'TBD')}
{dpi_summary}

Generate a detailed, professional BRD with ALL of the following sections. Use Markdown formatting with headers, bullet points, and tables where appropriate. Be specific, detailed, and actionable.
{"When this is a Telecom/Telco domain demand, use telecom-specific terminology (BSS, OSS, NOC, CDR, ARPU, MTTR, churn rate, subscriber, etc.), reference relevant telecom standards (3GPP, GSMA, ITU-T), include telecom-specific stakeholders (NOC Director, Revenue Assurance, Regulatory Affairs), and apply telecom KPIs and SLAs (Five-Nines availability, TPS throughput, MTTR targets, subscriber counts, ARPU impact)." if _is_telecom_demand(demand) else ""}

Respond in this EXACT JSON format (each section value is a markdown-formatted string):
{{
  "executive_summary": "## Executive Summary\\n\\n[2-3 paragraphs summarizing the demand, its business value, and strategic importance]",
  
  "business_objectives": "## Business Objectives\\n\\n[List 4-6 specific, measurable SMART objectives this project will achieve]",
  
  "project_scope": "## In Scope\\n\\n[Detailed description of what IS included in this project — features, processes, systems, user groups]",
  
  "out_of_scope": "## Out of Scope\\n\\n[Clear list of what is explicitly NOT included to manage expectations]",
  
  "stakeholders": "## Stakeholders\\n\\n[Table or list of key stakeholders: Role | Name/Title | Responsibility | Engagement Level]",
  
  "functional_requirements": "## Functional Requirements\\n\\n[Numbered list of 8-12 specific functional requirements in FR-XXX format]",
  
  "non_functional_requirements": "## Non-Functional Requirements\\n\\n[Performance, Security, Availability, Scalability, Usability requirements]",
  
  "business_rules": "## Business Rules\\n\\n[Key business rules, policies, and constraints that govern how the system must operate]",
  
  "assumptions_constraints": "## Assumptions & Constraints\\n\\n[List of assumptions made and constraints (technical, budget, timeline, regulatory)]",
  
  "risks_mitigation": "## Risks & Mitigation Strategies\\n\\n[Risk matrix: Risk | Probability | Impact | Mitigation Strategy]",
  
  "success_metrics": "## Success Metrics & KPIs\\n\\n[Measurable KPIs with baseline, target, and measurement method]",
  
  "implementation_timeline": "## Implementation Timeline\\n\\n[High-level phased plan with milestones and key deliverables]",
  
  "budget_estimate": "## Budget Estimate\\n\\n[Budget breakdown by phase/category with estimated costs]",
  
  "approvals": "## Approvals & Sign-off\\n\\n[Approval workflow: Role | Name | Signature | Date — with fields for IT Head, Business Owner, PMO, Finance]"
}}"""

        try:
            response = self.client.chat.completions.create(
                model=self.chat_model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a senior Business Analyst generating professional IT Business Requirements Documents. "
                            "Write in a formal, precise, and comprehensive style. "
                            "Always respond with valid JSON only."
                        )
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=4096,
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"BRD generation LLM error: {e}. Using template-based fallback.")
            return self._template_brd(demand, dpi_score)

    def _template_brd(self, demand: dict, dpi_score: dict) -> dict:
        """Template-based BRD fallback when LLM is unavailable.
        Provides domain-aware content for Telecom and generic IT demands.
        """
        title = demand['title']
        dept = demand['department']
        budget = demand.get('estimated_budget', 0) or 0
        effort = demand.get('estimated_effort_days', 90) or 90
        dpi = dpi_score.get('dpi_score', 'N/A') if dpi_score else 'N/A'
        requestor = demand.get('requestor_name', 'TBD')
        affected = demand.get('affected_users', 'TBD')
        description = demand.get('description', '')
        problem = demand.get('business_problem', '')
        outcome = demand.get('expected_outcome', '')

        is_telecom = _is_telecom_demand(demand)

        # ── Domain-aware section variants ─────────────────────────────────────
        if is_telecom:
            fr_prefix = "FR-T"
            nfr_block = (
                "## Non-Functional Requirements\n\n"
                "**Performance**: Alarm/event ingestion and processing latency < 500 ms at peak load; "
                "billing/transaction throughput ≥ 10,000 TPS scalable to 50,000 TPS.\n\n"
                "**Availability**: 99.999% (Five-Nines) uptime for network-critical components; "
                "99.99% for BSS/customer-facing systems. Planned maintenance windows ≤ 4 hours/quarter.\n\n"
                "**Security**: Mutual TLS (mTLS) for all OSS/BSS API integrations; RBAC with MFA enforced; "
                "subscriber PII encrypted at rest (AES-256) and in transit (TLS 1.3); "
                "Lawful Intercept (LI) interface compliant with ETSI TS 101 671.\n\n"
                "**Scalability**: Horizontal scale-out via Kubernetes to support 2× current subscriber/element "
                "count without architectural change; auto-scaling policies triggered at 70% resource utilisation.\n\n"
                "**Compliance**: GDPR / Data Protection Act — subscriber data retention ≤ 7 years; "
                "CDR data available for regulatory audit within 24 hours of request; "
                "Billing accuracy SLA ≥ 99.99% per Ofcom/TRAI/FCC requirements.\n\n"
                "**Interoperability**: Open APIs (RESTful / gRPC) conforming to TM Forum Open API standards "
                "(TMF620, TMF632, TMF679 as applicable); 3GPP Gy/Ro/Gx interface compliance for charging."
            )
            business_rules_block = (
                "## Business Rules\n\n"
                "**BR-01**: All billable CDRs and network events must be processed within 15 minutes of "
                "generation; unprocessed records must raise a P2 alert to the operations team.\n\n"
                "**BR-02**: Prepaid subscriber real-time charging (OCS/Gy) must enforce credit-limit checks "
                "within 100 ms to prevent negative-balance fraud.\n\n"
                "**BR-03**: Disputed invoices must be placed on billing hold within 4 business hours of "
                "customer dispute registration; no dunning actions may be triggered during active dispute.\n\n"
                "**BR-04**: All subscriber PII (name, address, MSISDN, IMSI) must be masked in non-production "
                "environments and must not be exported outside the designated data-sovereignty region.\n\n"
                "**BR-05**: System access must be revoked within 2 hours of a NOC/OSS operator account "
                "deactivation; privileged accounts require quarterly re-certification.\n\n"
                "**BR-06**: Automated remediation actions on live network elements require a dual-approval "
                "rule for P1 events; single-approval is sufficient for P2/P3 auto-heal runbooks.\n\n"
                "**BR-07**: Regulatory reports (e.g., service quality, billing accuracy submissions) must be "
                "generated and submitted within the statutory deadline; late submissions must trigger an "
                "executive-level escalation workflow."
            )
            stakeholders_block = (
                f"## Stakeholders\n\n"
                f"| Role | Title | Responsibility | Engagement |\n"
                f"|------|-------|----------------|------------|\n"
                f"| Executive Sponsor | Chief Technology Officer (CTO) | Programme funding, executive escalation | Monthly |\n"
                f"| Business Owner | {requestor} | Requirements sign-off, UAT approval | Weekly |\n"
                f"| Solution Architect | Principal Architect – BSS/OSS | Technical design authority | Weekly |\n"
                f"| Network Operations Lead | Director, Network Operations | NOC integration, operational readiness | Bi-weekly |\n"
                f"| Revenue Assurance Lead | Head of Revenue Assurance | Billing accuracy, revenue leakage metrics | Bi-weekly |\n"
                f"| Regulatory Affairs | Head of Regulatory Compliance | Telecom regulations (TRAI/Ofcom/FCC) | Monthly |\n"
                f"| Digital Channels Lead | Director, Customer Experience | Self-service and digital NPS targets | Bi-weekly |\n"
                f"| IT Project Manager | TBD | Project delivery, timeline management | Weekly |\n"
                f"| Vendor/SI Partner Lead | TBD | Platform delivery, integration | Weekly |\n"
                f"| End Users / NOC Engineers | {dept} Staff | UAT participation, operational adoption | As needed |"
            )
            risks_block = (
                "## Risks & Mitigation Strategies\n\n"
                "| Risk | Probability | Impact | Mitigation Strategy |\n"
                "|------|-------------|--------|---------------------|\n"
                "| Live network impact during integration | Medium | Critical | Lab/staging environment validation; phased rollout by network domain |\n"
                "| CDR / subscriber data migration corruption | Medium | High | Dual-run parallel processing for 90 days; automated reconciliation reports |\n"
                "| Telecom regulatory non-compliance | Low | Critical | Engage Regulatory Affairs from Day 1; pre-audit in Phase 3 |\n"
                "| OSS/BSS vendor integration complexity | High | High | Early technical spike in Phase 1; named vendor SME resources contractually committed |\n"
                "| Subscriber experience degradation during cutover | Medium | High | Phased migration by segment; 24/7 war room during cutover weekend |\n"
                "| Scope creep from network team change requests | High | Medium | Strict Change Control Board (CCB) process; freeze scope 6 weeks before UAT |\n"
                "| Key personnel attrition (specialised telecom skills) | Medium | Medium | Knowledge transfer sessions; backup SME pool; documentation standards |"
            )
            success_metrics_block = (
                "## Success Metrics & KPIs\n\n"
                "| KPI | Baseline | Target (12 months) | Measurement Method |\n"
                "|-----|----------|--------------------|--------------------|\n"
                "| MTTR (Mean Time To Restore) | Current baseline | ≤ 45 minutes | ServiceNow / NOC reports |\n"
                "| Network / Service Availability | 99.90% | 99.999% (Five-Nines) | OSS KPI engine |\n"
                "| Automation Rate (L1 incidents) | 0% | ≥ 65% | Platform audit logs |\n"
                "| Billing Accuracy SLA | < 99.9% | ≥ 99.99% | Revenue Assurance reports |\n"
                "| Subscriber Churn Rate | Baseline | Reduced by ≥ 20% | CRM subscriber reports |\n"
                "| Digital Self-Service Rate | Current % | ≥ 70% of interactions | Digital channel analytics |\n"
                "| Digital NPS | Baseline | ≥ +30 points improvement | Post-interaction surveys |\n"
                "| ARPU Impact | Baseline | ≥ +5% uplift | Finance / BI reporting |\n"
                "| Opex Reduction | Baseline | Per approved business case | Finance reporting |"
            )
            fr_examples = (
                f"## Functional Requirements\n\n"
                f"**{fr_prefix}-001**: The system SHALL integrate with existing OSS/BSS platforms via "
                f"REST/SOAP/gRPC APIs conforming to TM Forum Open API standards.\n\n"
                f"**{fr_prefix}-002**: The system SHALL process and store all subscriber usage events "
                f"(CDRs) in real time with end-to-end latency < 500 ms at peak throughput.\n\n"
                f"**{fr_prefix}-003**: The system SHALL enforce role-based access control (RBAC) with "
                f"MFA for all administrative and operational user accounts.\n\n"
                f"**{fr_prefix}-004**: The system SHALL provide a real-time operational dashboard "
                f"displaying domain-specific KPIs (MTTR, availability %, automation rate, subscriber counts).\n\n"
                f"**{fr_prefix}-005**: The system SHALL generate automated alerts and escalation "
                f"notifications for SLA breach events within 60 seconds of threshold crossing.\n\n"
                f"**{fr_prefix}-006**: The system SHALL maintain a full immutable audit trail of all "
                f"transactions, configuration changes, and automated actions with timestamp and actor identity.\n\n"
                f"**{fr_prefix}-007**: The system SHALL support data export in standard formats "
                f"(CSV, JSON, PDF) for regulatory reporting and operational analytics.\n\n"
                f"**{fr_prefix}-008**: The system SHALL integrate with the enterprise IAM/SSO "
                f"infrastructure (e.g., Active Directory / Azure AD) for centralised identity management.\n\n"
                f"**{fr_prefix}-009**: The system SHALL provide a subscriber/entity search capability "
                f"returning results within 2 seconds for any lookup across the full dataset.\n\n"
                f"**{fr_prefix}-010**: The system SHALL support horizontal scale-out on Kubernetes "
                f"to handle 2× current peak load without service interruption.\n\n"
                f"**{fr_prefix}-011**: The system SHALL comply with GDPR requirements — subscriber PII "
                f"must be masked/anonymised in non-production environments and purged per retention policy.\n\n"
                f"**{fr_prefix}-012**: The system SHALL provide APIs consumable by downstream platforms "
                f"(CRM, data warehouse, regulatory reporting tools) with documented OpenAPI 3.0 specifications."
            )
        else:
            fr_prefix = "FR"
            nfr_block = (
                "## Non-Functional Requirements\n\n"
                "**Performance**: System response time < 3 seconds for 95% of transactions under normal load; "
                "< 5 seconds under peak load.\n\n"
                "**Availability**: 99.5% uptime during business hours (8am–8pm, Monday–Friday); "
                "planned maintenance windows communicated 5 business days in advance.\n\n"
                "**Security**: Role-based access control (RBAC); data encrypted at rest (AES-256) and in "
                "transit (TLS 1.3); MFA enforced for all privileged accounts; "
                "OWASP Top 10 vulnerabilities addressed before go-live.\n\n"
                "**Scalability**: Architecture supports 2× current user load without performance degradation; "
                "cloud-native auto-scaling enabled.\n\n"
                "**Usability**: Achieve System Usability Scale (SUS) score of ≥ 75 in UAT; "
                "WCAG 2.1 AA accessibility compliance.\n\n"
                "**Disaster Recovery**: RPO ≤ 4 hours; RTO ≤ 8 hours; automated daily backups retained "
                "for 30 days."
            )
            business_rules_block = (
                "## Business Rules\n\n"
                "1. All requests submitted through the system must be approved by the department head "
                "before further processing.\n"
                "2. Demands or transactions exceeding $500K require ITSC committee approval.\n"
                "3. Data retention policy: 7 years for financial records; 3 years for operational data.\n"
                "4. System access must be revoked within 24 hours of an employee's departure or role change.\n"
                "5. Automated notifications must be sent to approvers within 15 minutes of a pending action "
                "exceeding its SLA.\n"
                "6. All configuration changes must be logged with timestamp, actor identity, and before/after "
                "state for audit purposes."
            )
            stakeholders_block = (
                f"## Stakeholders\n\n"
                f"| Role | Title | Responsibility | Engagement |\n"
                f"|------|-------|----------------|------------|\n"
                f"| Executive Sponsor | {dept} Head | Business ownership, funding approval | Monthly |\n"
                f"| Business Owner | {requestor} | Requirements sign-off, UAT approval | Weekly |\n"
                f"| Solution Architect | TBD | Technical design, architecture decisions | Weekly |\n"
                f"| IT Project Manager | TBD | Project delivery, timeline management | Weekly |\n"
                f"| Security Architect | TBD | Security design review, compliance sign-off | Bi-weekly |\n"
                f"| End Users | {dept} Staff ({affected} affected) | UAT participation, adoption | As needed |"
            )
            risks_block = (
                "## Risks & Mitigation Strategies\n\n"
                "| Risk | Probability | Impact | Mitigation Strategy |\n"
                "|------|-------------|--------|---------------------|\n"
                "| Scope creep | Medium | High | Strict change control process; CCB approval for all scope changes |\n"
                "| Resource unavailability (key SMEs) | Medium | High | Early resource booking; identify backup resources |\n"
                "| Integration complexity with legacy systems | Low | High | Early technical spike; phased integration approach |\n"
                "| User adoption resistance | Medium | Medium | Change management programme; champion network; training |\n"
                "| Data quality issues during migration | Medium | High | Data profiling in Phase 1; cleansing sprint before migration |\n"
                "| Security vulnerabilities | Low | Critical | Security review at each phase gate; penetration test before go-live |"
            )
            success_metrics_block = (
                "## Success Metrics & KPIs\n\n"
                "| KPI | Baseline | Target | Measurement Method |\n"
                "|-----|----------|--------|--------------------|\n"
                "| Process efficiency (cycle time) | Current manual effort | ≥ 30% reduction | Time tracking / process logs |\n"
                "| User satisfaction (NPS) | N/A | NPS ≥ 40 | Post-launch survey |\n"
                "| Error / rework rate | Current baseline | ≥ 50% reduction | System audit logs |\n"
                "| Task completion time | Current average | ≥ 25% improvement | User analytics |\n"
                "| System adoption rate | 0% | ≥ 85% within 6 months | Login / usage analytics |\n"
                "| Cost savings delivered | Baseline | Per approved business case | Finance reporting |"
            )
            fr_examples = (
                f"## Functional Requirements\n\n"
                f"**{fr_prefix}-001**: The system SHALL allow authorised users to submit, track, and manage "
                f"requests through a web-based interface accessible on desktop and mobile devices.\n\n"
                f"**{fr_prefix}-002**: The system SHALL implement role-based access control (RBAC) with a "
                f"minimum of four roles: Administrator, Approver, Requestor, and Read-Only Viewer.\n\n"
                f"**{fr_prefix}-003**: The system SHALL send automated email and in-app notifications for "
                f"key workflow events (submission, approval, rejection, SLA breach).\n\n"
                f"**{fr_prefix}-004**: The system SHALL maintain a complete, immutable audit trail for all "
                f"data changes and user actions with timestamp and user identity.\n\n"
                f"**{fr_prefix}-005**: The system SHALL support data export in CSV, Excel, and PDF formats "
                f"for all standard reports and search result sets.\n\n"
                f"**{fr_prefix}-006**: The system SHALL integrate with existing enterprise systems via "
                f"documented RESTful APIs (OpenAPI 3.0 specification).\n\n"
                f"**{fr_prefix}-007**: The system SHALL provide a configurable dashboard with real-time "
                f"reporting and KPI visualisations for management and operational users.\n\n"
                f"**{fr_prefix}-008**: The system SHALL support multi-device access (desktop, tablet, mobile) "
                f"with a responsive UI achieving WCAG 2.1 AA accessibility compliance.\n\n"
                f"**{fr_prefix}-009**: The system SHALL integrate with the enterprise SSO/IAM platform "
                f"(Azure AD / Active Directory) for centralised authentication.\n\n"
                f"**{fr_prefix}-010**: The system SHALL provide configurable workflow rules allowing "
                f"administrators to define approval chains, SLA thresholds, and escalation paths.\n\n"
                f"**{fr_prefix}-011**: The system SHALL perform full-text search across all records, "
                f"returning results within 2 seconds for datasets up to 1 million records.\n\n"
                f"**{fr_prefix}-012**: The system SHALL allow bulk data import via structured CSV/Excel "
                f"templates with validation feedback before commit."
            )

        # ── Common sections ────────────────────────────────────────────────────
        return {
            "executive_summary": (
                f"## Executive Summary\n\n"
                f"This Business Requirements Document (BRD) outlines the requirements for the "
                f"**{title}** initiative submitted by the {dept} department.\n\n"
                f"The demand has been evaluated through the Demand Prioritisation Index (DPI) and "
                f"received a score of **{dpi}/100**, confirming strategic alignment and business value. "
                f"The estimated investment of **${budget:,.0f}** over **{effort} business days** is "
                f"expected to deliver measurable operational improvements and a positive return on investment.\n\n"
                f"**Business Problem**: {problem[:300] if problem else 'Documented in the demand submission.'}\n\n"
                f"**Expected Outcome**: {outcome[:300] if outcome else 'Documented in the demand submission.'}\n\n"
                f"This document serves as the formal basis for project initiation, resource planning, "
                f"and stakeholder alignment. All parties should review and approve this BRD before "
                f"project kick-off."
            ),

            "business_objectives": (
                f"## Business Objectives\n\n"
                f"The following SMART objectives define the success criteria for the **{title}** project:\n\n"
                f"1. **Primary Objective**: Resolve the core business problem — "
                f"{problem[:150] if problem else 'as documented in the demand submission'} — "
                f"within the approved timeline and budget.\n"
                f"2. **Operational Efficiency**: Deliver a measurable improvement in process efficiency "
                f"within the {dept} department, reducing manual effort and error rates.\n"
                f"3. **Financial Return**: Achieve a positive ROI within 18 months of go-live, "
                f"with costs offset by savings or revenue uplift validated by Finance.\n"
                f"4. **User Experience**: Improve end-user satisfaction scores for {affected} affected "
                f"users to ≥ 80% positive within 6 months of deployment.\n"
                f"5. **Strategic Alignment**: Directly advance the organisation's digital transformation "
                f"roadmap and technology modernisation goals.\n"
                f"6. **Compliance & Risk Reduction**: Ensure the solution meets all applicable regulatory, "
                f"security, and data governance standards from day one."
            ),

            "project_scope": (
                f"## In Scope\n\n"
                f"The following items are **included** within this project:\n\n"
                f"- Design, build, test, and deployment of the solution described in demand **{demand.get('demand_id', 'TBD')}**: "
                f"{description[:200] if description else title}\n"
                f"- Integration with existing {dept} systems, workflows, and data sources\n"
                f"- Role-based access control and user provisioning aligned with the enterprise IAM/SSO platform\n"
                f"- End-to-end testing including Unit Testing, System Integration Testing (SIT), and "
                f"User Acceptance Testing (UAT) with key stakeholders\n"
                f"- Operational dashboards, reports, and data export capabilities\n"
                f"- End-user training programme (instructor-led and self-paced materials)\n"
                f"- Technical and user documentation (solution design, runbooks, user guides)\n"
                f"- Post-deployment hypercare support for 90 days (warranty period)\n"
                f"- Data migration for records within the agreed scope and date range"
            ),

            "out_of_scope": (
                "## Out of Scope\n\n"
                "The following items are **explicitly excluded** from this project to manage expectations "
                "and prevent scope creep:\n\n"
                "- Migration of historical records beyond the agreed data cutover date/window\n"
                "- Changes to third-party vendor systems not owned by the project team\n"
                "- Hardware procurement (unless specifically approved as part of the budget)\n"
                "- Ongoing BAU operational support after the 90-day warranty period ends\n"
                "- New feature development raised after the scope freeze date (to be captured as "
                "Phase 2 demand)\n"
                "- Business process redesign outside the defined workflow boundaries\n"
                "- Training for users in departments not listed in the stakeholder register"
            ),

            "stakeholders": stakeholders_block,
            "functional_requirements": fr_examples,
            "non_functional_requirements": nfr_block,
            "business_rules": business_rules_block,

            "assumptions_constraints": (
                f"## Assumptions & Constraints\n\n"
                f"### Assumptions\n"
                f"- Subject matter experts (SMEs) from the {dept} department will be available for "
                f"requirements workshops and UAT sessions as scheduled.\n"
                f"- The approved budget of **${budget:,.0f}** is available and will not require "
                f"re-approval during the project.\n"
                f"- Existing IT infrastructure is capable of supporting the solution; any required "
                f"infrastructure upgrades will be raised as a separate work order.\n"
                f"- Stakeholders will provide timely reviews and sign-offs within agreed SLAs "
                f"(maximum 5 business days per review cycle).\n"
                f"- Third-party APIs and integration endpoints will be available in the development "
                f"and staging environments before the integration sprint begins.\n\n"
                f"### Constraints\n"
                f"- **Timeline**: Project must be completed within **{effort} working days** from "
                f"approved project start date.\n"
                f"- **Budget**: Hard cap of **${budget:,.0f}** — contingency already included; "
                f"any overage requires Change Control Board (CCB) approval.\n"
                f"- **Security & Compliance**: Solution must comply with EY / enterprise security "
                f"standards, GDPR/data protection regulations, and relevant industry standards.\n"
                f"- **Technology Stack**: Solution must align with the approved enterprise technology "
                f"stack and cloud platform; deviations require Architecture Review Board (ARB) approval.\n"
                f"- **Resource**: Named project team must be dedicated ≥ 80% to this project during "
                f"active phases."
            ),

            "risks_mitigation": risks_block,
            "success_metrics": success_metrics_block,

            "implementation_timeline": (
                f"## Implementation Timeline\n\n"
                f"| Phase | Duration | Key Activities & Deliverables |\n"
                f"|-------|----------|-------------------------------|\n"
                f"| **Phase 1: Discovery & Requirements** | 2–3 weeks | Stakeholder workshops, detailed requirements, architecture decision records, project charter sign-off |\n"
                f"| **Phase 2: Solution Design** | 2–3 weeks | Solution architecture, UI/UX design, data model, integration design, security review |\n"
                f"| **Phase 3: Development – Sprint 1** | {max(3, effort // 25)} weeks | Core platform build, unit testing, CI/CD pipeline setup |\n"
                f"| **Phase 4: Development – Sprint 2** | {max(3, effort // 25)} weeks | Integration development, API connections, secondary features |\n"
                f"| **Phase 5: Testing (SIT & UAT)** | 2–3 weeks | System integration testing, performance testing, UAT with business stakeholders |\n"
                f"| **Phase 6: Go-Live Preparation** | 1 week | Production deployment, data migration, go/no-go decision, cutover plan execution |\n"
                f"| **Phase 7: Hypercare & Stabilisation** | 4 weeks | 24/7 hypercare support, defect resolution, performance optimisation, handover to BAU |\n\n"
                f"**Total estimated duration**: ~{max(12, effort // 5)} weeks"
            ),

            "budget_estimate": (
                f"## Budget Estimate\n\n"
                f"| Category | Estimated Cost | % of Total |\n"
                f"|----------|---------------|------------|\n"
                f"| Solution Design & Architecture | ${budget * 0.10:,.0f} | 10% |\n"
                f"| Software Development | ${budget * 0.40:,.0f} | 40% |\n"
                f"| Infrastructure & Cloud | ${budget * 0.12:,.0f} | 12% |\n"
                f"| System Integration & Testing | ${budget * 0.13:,.0f} | 13% |\n"
                f"| Project Management & Governance | ${budget * 0.08:,.0f} | 8% |\n"
                f"| Training & Change Management | ${budget * 0.07:,.0f} | 7% |\n"
                f"| Contingency Reserve (10%) | ${budget * 0.10:,.0f} | 10% |\n"
                f"| **Total Approved Budget** | **${budget:,.0f}** | **100%** |\n\n"
                f"> *Note: Contingency is held in reserve and released only with Change Control Board approval.*"
            ),

            "approvals": (
                "## Approvals & Sign-off\n\n"
                "By signing below, the named approvers confirm they have reviewed this BRD and "
                "approve the project to proceed to the next phase.\n\n"
                "| Role | Name | Signature | Date |\n"
                "|------|------|-----------|------|\n"
                "| Business Owner / Requestor | | | |\n"
                "| Department Head / Sponsor | | | |\n"
                "| IT Head / CTO | | | |\n"
                "| PMO Lead | | | |\n"
                "| Finance Controller | | | |\n"
                "| Security & Compliance | | | |\n"
                "| CIO / CITO | | | |"
            ),
        }

    def run(self, demand: dict, dpi_score: dict) -> dict:
        """Main entry point for the BRD Generator Agent."""
        brd_content = self.generate_brd(demand, dpi_score)
        return brd_content

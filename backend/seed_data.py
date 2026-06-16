"""
Synthetic data seeder for ITDM platform.
Generates realistic IT demand records across multiple departments.
"""
import sys
import os
import json
import random
import numpy as np
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, SessionLocal, Base
from app.models import Demand, DeduplicationResult, DPIScore, BRD

Base.metadata.create_all(bind=engine)

# ─── Synthetic demand templates ───────────────────────────────────────────────

DEPARTMENTS = ["Finance", "HR", "IT", "Operations", "Sales", "Legal & Compliance", "Supply Chain", "Customer Experience"]
BUSINESS_UNITS = ["Corporate", "APAC", "EMEA", "Americas", "Digital", "Shared Services"]
PROJECT_TYPES = ["New System", "Enhancement", "Integration", "Compliance", "Infrastructure", "Analytics", "Migration"]
STATUSES_WEIGHTED = [
    ("New", 0.15), ("Under Review", 0.10), ("Duplicate", 0.10),
    ("Scored", 0.25), ("BRD Generated", 0.20), ("Approved", 0.15), ("Rejected", 0.05)
]
PRIORITIES = ["Critical", "High", "Medium", "Low"]

DEMANDS_DATA = [
    # Finance
    {
        "title": "Automated Accounts Payable Processing System",
        "description": "Implement an AI-powered automated accounts payable (AP) processing system to eliminate manual invoice processing. The system should use OCR and ML to extract data from invoices, validate against purchase orders, and auto-approve payments within defined thresholds.",
        "department": "Finance",
        "project_type": "New System",
        "business_problem": "Currently processing 50,000+ invoices monthly manually, resulting in $2.1M annual labor costs, 15% error rate, and average payment cycle of 45 days causing vendor relationship issues.",
        "expected_outcome": "Reduce AP processing cost by 70%, achieve 99.5% accuracy, reduce payment cycle to 7 days, and improve vendor satisfaction scores.",
        "estimated_budget": 850000,
        "estimated_effort_days": 120,
        "affected_users": 45,
        "requestor_name": "Sarah Chen",
        "requestor_email": "sarah.chen@company.com"
    },
    {
        "title": "Real-Time Financial Consolidation Dashboard",
        "description": "Build a real-time financial consolidation and reporting dashboard that aggregates data from 12 ERP systems across global entities, providing CFO and finance leadership with instant visibility into P&L, cash flow, and variance analysis.",
        "department": "Finance",
        "project_type": "Analytics",
        "business_problem": "Monthly close takes 15 days due to manual consolidation from multiple systems. CFO lacks real-time visibility, leading to delayed strategic decisions worth millions.",
        "expected_outcome": "Reduce month-end close from 15 days to 3 days, provide real-time dashboards to 200 finance users, enable data-driven decisions.",
        "estimated_budget": 1200000,
        "estimated_effort_days": 180,
        "affected_users": 200,
        "requestor_name": "Michael Torres",
        "requestor_email": "michael.torres@company.com"
    },
    # HR
    {
        "title": "Employee Self-Service Portal with AI Chatbot",
        "description": "Develop a comprehensive employee self-service (ESS) portal integrated with an AI chatbot to handle HR queries, leave requests, payroll inquiries, and benefits management without HR team intervention.",
        "department": "HR",
        "project_type": "New System",
        "business_problem": "HR team receives 2,500 routine queries per month consuming 60% of capacity. Employee satisfaction with HR services is 52% due to slow response times averaging 2 days.",
        "expected_outcome": "Deflect 80% of routine HR queries to self-service, improve HR satisfaction score to 85%, free HR team for strategic activities.",
        "estimated_budget": 650000,
        "estimated_effort_days": 90,
        "affected_users": 8500,
        "requestor_name": "Priya Sharma",
        "requestor_email": "priya.sharma@company.com"
    },
    {
        "title": "AI-Powered Recruitment and Talent Acquisition Platform",
        "description": "Implement an AI-driven recruitment platform with automated resume screening, candidate matching, interview scheduling, and bias detection to improve quality of hire and reduce time-to-fill positions.",
        "department": "HR",
        "project_type": "New System",
        "business_problem": "Average time-to-fill is 67 days (industry avg: 41 days). Recruiter spends 73% of time on administrative tasks. Quality of hire metrics declining with 22% first-year attrition.",
        "expected_outcome": "Reduce time-to-fill to 35 days, improve quality of hire by 30%, reduce recruiter administrative work by 60%.",
        "estimated_budget": 450000,
        "estimated_effort_days": 75,
        "affected_users": 25,
        "requestor_name": "James Wilson",
        "requestor_email": "james.wilson@company.com"
    },
    # IT / Infrastructure
    {
        "title": "Cloud Migration of Legacy On-Premise ERP",
        "description": "Migrate the 15-year-old on-premise SAP ERP system to SAP S/4HANA cloud to modernize the technology stack, reduce infrastructure costs, and enable future digital capabilities.",
        "department": "IT",
        "project_type": "Migration",
        "business_problem": "Legacy ERP on hardware that is end-of-life in 18 months. Annual infrastructure cost of $3.2M. System inability to support digital transformation roadmap. Vendor support ending.",
        "expected_outcome": "Reduce infrastructure costs by 40%, improve system performance by 50%, enable cloud-native capabilities, achieve 99.9% availability.",
        "estimated_budget": 4500000,
        "estimated_effort_days": 365,
        "affected_users": 2200,
        "requestor_name": "David Kim",
        "requestor_email": "david.kim@company.com"
    },
    {
        "title": "Zero-Trust Network Security Architecture Implementation",
        "description": "Implement a zero-trust security architecture across the enterprise to replace the perimeter-based security model, including identity-based access controls, micro-segmentation, and continuous verification.",
        "department": "IT",
        "project_type": "Infrastructure",
        "business_problem": "Recent security audit identified critical vulnerabilities in current perimeter-based model. 3 near-miss incidents in past year. Regulatory requirement to achieve zero-trust by end of year.",
        "expected_outcome": "Achieve zero-trust certification, reduce attack surface by 70%, meet regulatory requirements, prevent estimated $15M in potential breach costs.",
        "estimated_budget": 2800000,
        "estimated_effort_days": 270,
        "affected_users": 12000,
        "requestor_name": "Lisa Park",
        "requestor_email": "lisa.park@company.com"
    },
    # Operations
    {
        "title": "IoT-Enabled Predictive Maintenance System",
        "description": "Deploy IoT sensors and AI-powered predictive maintenance system across 5 manufacturing plants to predict equipment failures before they occur, reducing unplanned downtime and maintenance costs.",
        "department": "Operations",
        "project_type": "New System",
        "business_problem": "Unplanned downtime costs $180K per hour and averages 240 hours annually across all facilities. Reactive maintenance costs 3x more than preventive. 40% of equipment failures are predictable.",
        "expected_outcome": "Reduce unplanned downtime by 60%, cut maintenance costs by 25% ($2.1M annual savings), extend equipment life by 20%.",
        "estimated_budget": 3200000,
        "estimated_effort_days": 240,
        "affected_users": 350,
        "requestor_name": "Robert Martinez",
        "requestor_email": "robert.martinez@company.com"
    },
    {
        "title": "Supply Chain Visibility and Digital Control Tower",
        "description": "Build an end-to-end supply chain visibility platform providing real-time tracking of orders, inventory, and shipments across the entire supply chain network with AI-driven disruption alerts.",
        "department": "Supply Chain",
        "project_type": "Analytics",
        "business_problem": "Blind spots in supply chain led to $5.4M in excess inventory and $3.2M in expediting costs last year. Average response time to supply disruptions is 4 days vs. industry best of 4 hours.",
        "expected_outcome": "Achieve end-to-end supply chain visibility, reduce excess inventory by 30%, cut expediting costs by 50%, reduce disruption response from 4 days to 4 hours.",
        "estimated_budget": 1800000,
        "estimated_effort_days": 200,
        "affected_users": 120,
        "requestor_name": "Amanda Johnson",
        "requestor_email": "amanda.johnson@company.com"
    },
    # Sales
    {
        "title": "AI-Powered CRM Enhancement with Predictive Sales Analytics",
        "description": "Enhance existing Salesforce CRM with AI capabilities including lead scoring, churn prediction, deal win probability, and next-best-action recommendations to improve sales team effectiveness.",
        "department": "Sales",
        "project_type": "Enhancement",
        "business_problem": "Sales win rate at 22% vs. industry average of 28%. Sales cycle averaging 87 days. Reps spending 65% of time on non-selling activities. No predictive capability to identify at-risk deals.",
        "expected_outcome": "Improve win rate to 28%, reduce sales cycle by 20 days, increase quota attainment by 15%, reduce non-selling time to 40%.",
        "estimated_budget": 750000,
        "estimated_effort_days": 100,
        "affected_users": 450,
        "requestor_name": "Chris Anderson",
        "requestor_email": "chris.anderson@company.com"
    },
    # Legal & Compliance
    {
        "title": "GDPR and Data Privacy Compliance Automation",
        "description": "Implement automated GDPR compliance tools including data discovery, consent management, subject access request (SAR) processing, and privacy impact assessment workflows.",
        "department": "Legal & Compliance",
        "project_type": "Compliance",
        "business_problem": "Manual GDPR compliance processes create significant legal risk. SAR response averaging 28 days (legal requirement: 30 days). Recent ICO inquiry. GDPR fines can reach 4% of global revenue.",
        "expected_outcome": "Achieve full GDPR compliance, reduce SAR response time to 5 days, automate 80% of privacy workflows, eliminate regulatory risk exposure.",
        "estimated_budget": 580000,
        "estimated_effort_days": 80,
        "affected_users": 30,
        "requestor_name": "Rachel Green",
        "requestor_email": "rachel.green@company.com"
    },
    # Customer Experience
    {
        "title": "Omnichannel Customer Experience Platform",
        "description": "Implement a unified omnichannel customer experience platform integrating web, mobile, contact center, and in-store touchpoints to provide seamless, personalized customer journeys.",
        "department": "Customer Experience",
        "project_type": "New System",
        "business_problem": "Customer satisfaction score of 67 (target: 80+). 40% of customers interact across 3+ channels but experience is fragmented. NPS of 22 vs. competitor average of 45. Losing $8M annually to competitors.",
        "expected_outcome": "Improve CSAT to 82, increase NPS to 45, reduce customer effort score by 35%, achieve 360° customer view across all channels.",
        "estimated_budget": 2200000,
        "estimated_effort_days": 250,
        "affected_users": 15000,
        "requestor_name": "Nicole Brown",
        "requestor_email": "nicole.brown@company.com"
    },
    # Duplicates (similar to existing ones for dedup testing)
    {
        "title": "Invoice Processing Automation Tool",
        "description": "We need a tool to automate our accounts payable invoice processing. Currently doing this manually which is error-prone and expensive. Need OCR and machine learning to process invoices automatically.",
        "department": "Finance",
        "project_type": "New System",
        "business_problem": "Manual invoice processing is too slow and costly. High error rates and delays in payments to vendors.",
        "expected_outcome": "Automate AP invoice processing, reduce errors and processing time.",
        "estimated_budget": 750000,
        "estimated_effort_days": 110,
        "affected_users": 40,
        "requestor_name": "Tom Harris",
        "requestor_email": "tom.harris@company.com"
    },
    # More unique demands
    {
        "title": "Data Lake and Advanced Analytics Platform",
        "description": "Build an enterprise data lake on Azure to consolidate data from 40+ source systems, enabling self-service analytics, ML model deployment, and data democratization across the organization.",
        "department": "IT",
        "project_type": "Analytics",
        "business_problem": "Data siloed across 40+ systems. Analytics team spends 80% of time on data preparation. Business units making decisions on incomplete data. 6 months to deliver standard analytics projects.",
        "expected_outcome": "Reduce data prep time by 70%, enable self-service analytics for 500 users, reduce analytics project delivery from 6 months to 3 weeks.",
        "estimated_budget": 3500000,
        "estimated_effort_days": 300,
        "affected_users": 500,
        "requestor_name": "Alex Thompson",
        "requestor_email": "alex.thompson@company.com"
    },
    {
        "title": "Automated Regulatory Reporting for Basel IV",
        "description": "Implement automated regulatory reporting system to meet Basel IV requirements with automated data aggregation, calculation engines, and submission workflows for regulatory reports.",
        "department": "Finance",
        "project_type": "Compliance",
        "business_problem": "Basel IV comes into effect Q1 next year. Current manual process cannot scale to meet new requirements. Risk of regulatory penalties starting at $500K per reporting failure.",
        "expected_outcome": "Achieve 100% Basel IV compliance by regulatory deadline, automate 95% of regulatory reporting workflows, eliminate manual errors.",
        "estimated_budget": 1650000,
        "estimated_effort_days": 150,
        "affected_users": 80,
        "requestor_name": "Emma Davies",
        "requestor_email": "emma.davies@company.com"
    },
    {
        "title": "Employee Learning Management System (LMS) Upgrade",
        "description": "Upgrade the current outdated LMS to a modern platform with AI-powered learning paths, microlearning, skills tracking, and integration with HR systems for automated training assignment.",
        "department": "HR",
        "project_type": "Enhancement",
        "business_problem": "Current LMS (8 years old) has 35% adoption rate. Mandatory compliance training completion at 67% risking regulatory penalties. Skills gap visibility is poor. Annual license cost $450K for poor functionality.",
        "expected_outcome": "Achieve 90% LMS adoption, 100% compliance training completion, improve skills visibility, reduce annual licensing cost by 30%.",
        "estimated_budget": 420000,
        "estimated_effort_days": 60,
        "affected_users": 8500,
        "requestor_name": "Mark Johnson",
        "requestor_email": "mark.johnson@company.com"
    },
    {
        "title": "Robotic Process Automation (RPA) Center of Excellence",
        "description": "Establish an enterprise RPA Center of Excellence with a scalable bot farm to automate repetitive business processes across Finance, HR, Operations and IT, targeting 50+ automation candidates.",
        "department": "Operations",
        "project_type": "Infrastructure",
        "business_problem": "Estimated 2.2M hours annually spent on repetitive manual tasks. No enterprise-wide automation strategy. Individual departments building shadow IT bots with no governance or reusability.",
        "expected_outcome": "Automate 50+ processes saving 800K hours annually ($18M), establish governance framework, achieve 300% ROI within 18 months.",
        "estimated_budget": 1200000,
        "estimated_effort_days": 180,
        "affected_users": 1200,
        "requestor_name": "Sophia Lee",
        "requestor_email": "sophia.lee@company.com"
    },

    # ── Telecom Domain Demands ─────────────────────────────────────────────────
    {
        "title": "5G Network Operations Center (NOC) Automation Platform",
        "description": "Implement an AI-powered Network Operations Center (NOC) automation platform to enable real-time 5G network fault detection, root cause analysis, and automated remediation across the RAN, Core, and Transport layers. The platform will integrate with existing OSS/NMS systems (Ericsson ENM, Nokia NetAct) and leverage ML-based anomaly detection to reduce MTTR and improve network KPIs.",
        "department": "IT",
        "project_type": "New System",
        "business_problem": "Current NOC operates with 480 level-1 engineers manually monitoring 120,000+ network elements 24/7. Mean Time To Restore (MTTR) averages 4.2 hours vs. industry benchmark of 45 minutes. Annual cost of network downtime is estimated at $34M. Approximately 65% of incidents could be auto-resolved but are handled manually due to lack of automation tooling.",
        "expected_outcome": "Reduce MTTR from 4.2 hours to under 45 minutes. Automate 65% of Level-1 incident resolution. Achieve 99.999% (Five Nines) network uptime SLA. Reduce NOC operational costs by $12M annually through workforce redeployment.",
        "estimated_budget": 5800000,
        "estimated_effort_days": 300,
        "affected_users": 480,
        "requestor_name": "Tariq Al-Hassan",
        "requestor_email": "tariq.alhassan@telecom.com"
    },
    {
        "title": "BSS Modernization — Convergent Billing & Revenue Management",
        "description": "Replace the legacy monolithic billing platform (15-year-old Kenan/Arbor system) with a cloud-native, micro-services-based convergent billing and revenue management system supporting 5G, IoT, and enterprise B2B/B2C products. The new BSS must support real-time charging (Gy/Ro interfaces), policy management (PCRF), partner settlement, and multi-currency billing for 28 million subscribers across prepaid and postpaid segments.",
        "department": "IT",
        "project_type": "Migration",
        "business_problem": "Legacy billing system processes 28M subscriber invoices monthly but cannot support 5G monetization models (network slicing, QoS-based billing), IoT micro-transactions, or B2B enterprise contracts. System fails to process peak loads of 18,000 TPS causing billing delays and revenue leakage estimated at $45M annually. Vendor support ends in 18 months.",
        "expected_outcome": "Enable real-time convergent billing for 5G/IoT/B2B products. Achieve processing capacity of 50,000 TPS. Eliminate revenue leakage saving $45M annually. Reduce bill production cycle from 3 days to 4 hours. Achieve 99.99% billing accuracy SLA.",
        "estimated_budget": 12500000,
        "estimated_effort_days": 540,
        "affected_users": 28000000,
        "requestor_name": "Preethi Nair",
        "requestor_email": "preethi.nair@telecom.com"
    },
    {
        "title": "Customer Self-Service Portal with eSIM & Digital Onboarding",
        "description": "Develop a next-generation customer self-service portal and mobile app supporting eSIM provisioning, digital SIM swap, plan upgrades, usage analytics, number portability requests, and AI-powered chatbot for 24/7 support. Must integrate with BSS/CRM (Salesforce), OSS provisioning (Amdocs), and the GSMA RSP (Remote SIM Provisioning) infrastructure for eSIM management.",
        "department": "Customer Experience",
        "project_type": "New System",
        "business_problem": "68% of customer interactions still handled through costly call-centre agents at $8.50 per interaction vs. $0.40 for digital self-service. Digital NPS is 18 vs. competitor average of 52. eSIM adoption is blocked by lack of digital provisioning capability causing loss of 85,000 device-only customers to competitors annually. CSAT score of 58% is below regulatory threshold.",
        "expected_outcome": "Shift 70% of interactions to digital self-service channel. Reduce cost-per-contact from $8.50 to $1.20. Improve digital NPS from 18 to 48. Enable eSIM digital provisioning capturing 85,000+ new device customers. Achieve CSAT of 82% within 12 months of go-live.",
        "estimated_budget": 3400000,
        "estimated_effort_days": 210,
        "affected_users": 4200000,
        "requestor_name": "Lena Müller",
        "requestor_email": "lena.muller@telecom.com"
    },
    {
        "title": "AI-Powered Churn Prediction & Retention Management Platform",
        "description": "Build an enterprise AI/ML platform for subscriber churn prediction, proactive retention offer management, and campaign orchestration. The platform will ingest 360° customer data (usage, billing, network quality, CRM interactions, social sentiment) to generate real-time churn propensity scores, trigger personalised retention offers via CRM, and measure offer effectiveness through closed-loop analytics.",
        "department": "Sales",
        "project_type": "Analytics",
        "business_problem": "Annual subscriber churn rate of 2.8% results in loss of 784,000 subscribers and $320M in annual recurring revenue (ARR). Retention teams operate reactively — 80% of churned customers showed detectable signals 60+ days prior to churn. Current segmentation is static (monthly batch), no real-time propensity scoring. Retention campaigns are untargeted with a 3.2% conversion rate vs. industry best of 18%.",
        "expected_outcome": "Reduce voluntary churn from 2.8% to 1.8%, saving $114M in ARR. Achieve real-time churn scoring with <2 minute latency. Improve retention campaign conversion rate from 3.2% to 15%. Enable personalised offers for top 20% high-value subscribers at risk.",
        "estimated_budget": 2750000,
        "estimated_effort_days": 180,
        "affected_users": 1200,
        "requestor_name": "James Okonkwo",
        "requestor_email": "james.okonkwo@telecom.com"
    },
    {
        "title": "Network Inventory & Physical Asset Management System",
        "description": "Implement an end-to-end network inventory and physical asset management system to provide a single source of truth for all active and passive network assets — including fibre, towers, RAN equipment, IP routers, and data centre assets across 42,000+ sites. The system must support GIS-based visualisation, automated discovery via network probes, lifecycle management, and integration with field workforce management (ClickSoftware) and financial asset register (SAP).",
        "department": "Operations",
        "project_type": "New System",
        "business_problem": "Network inventory is fragmented across 11 legacy systems with an estimated 35% data inaccuracy rate. Engineers spend 2.1 hours per work order searching across systems for correct asset data. Incorrect inventory data causes 15% of service provisioning failures and contributes to $22M in stranded capital assets that are paid for but not tracked. Regulatory audit in 9 months requires certified asset inventory.",
        "expected_outcome": "Achieve single source of truth with 98%+ inventory accuracy. Reduce provisioning failures attributable to inventory errors from 15% to under 2%. Free engineer time worth $4.5M annually. Identify and recover $22M in stranded assets. Pass regulatory audit with full compliance.",
        "estimated_budget": 4100000,
        "estimated_effort_days": 270,
        "affected_users": 3200,
        "requestor_name": "Yusuf Abdi",
        "requestor_email": "yusuf.abdi@telecom.com"
    }
]


def generate_mock_embedding(text: str) -> str:
    """Generate deterministic mock embedding vector."""
    import hashlib
    hash_val = hashlib.md5(text.encode()).hexdigest()
    np.random.seed(int(hash_val[:8], 16) % (2**31))
    vec = np.random.randn(1536)
    # Normalize
    norm = np.linalg.norm(vec)
    vec = vec / norm if norm > 0 else vec
    return json.dumps(vec.tolist())


def random_date(start_days_ago: int = 180, end_days_ago: int = 1):
    days = random.randint(end_days_ago, start_days_ago)
    return datetime.now() - timedelta(days=days)


def seed_database():
    db = SessionLocal()
    try:
        # Clear existing data
        db.query(BRD).delete()
        db.query(DPIScore).delete()
        db.query(DeduplicationResult).delete()
        db.query(Demand).delete()
        db.commit()
        print("Cleared existing data.")

        created_demands = []

        for i, data in enumerate(DEMANDS_DATA):
            # Weighted status selection
            statuses = [s for s, _ in STATUSES_WEIGHTED]
            weights = [w for _, w in STATUSES_WEIGHTED]
            status = random.choices(statuses, weights=weights, k=1)[0]

            # Last demand is duplicate for testing
            if i == len(DEMANDS_DATA) - 1:
                status = "Duplicate"
            elif i < 2:
                status = "New"

            demand = Demand(
                demand_id=f"DMD-{str(i + 1).zfill(4)}",
                title=data["title"],
                description=data["description"],
                requestor_name=data["requestor_name"],
                requestor_email=data["requestor_email"],
                department=data["department"],
                business_unit=random.choice(BUSINESS_UNITS),
                project_type=data["project_type"],
                estimated_budget=data["estimated_budget"],
                estimated_effort_days=data["estimated_effort_days"],
                expected_start_date="2025-Q3",
                expected_completion_date="2026-Q1",
                business_problem=data["business_problem"],
                expected_outcome=data["expected_outcome"],
                affected_users=data["affected_users"],
                status=status,
                embedding_vector=generate_mock_embedding(data["title"] + " " + data["description"][:200])
            )

            # Assign priority based on budget heuristic
            budget = data["estimated_budget"]
            if budget >= 2000000:
                demand.priority = "Critical"
            elif budget >= 800000:
                demand.priority = "High"
            elif budget >= 400000:
                demand.priority = "Medium"
            else:
                demand.priority = "Low"

            db.add(demand)
            db.flush()
            created_demands.append(demand)

            # Add deduplication result for demands that have progressed
            if status in ["Duplicate", "Under Review", "Scored", "BRD Generated", "Approved", "Rejected"]:
                is_dup = status == "Duplicate"
                dedup = DeduplicationResult(
                    demand_id=demand.id,
                    is_duplicate=is_dup,
                    duplicate_of_demand_id="DMD-0001" if is_dup else None,
                    similarity_score=0.91 if is_dup else round(random.uniform(0.1, 0.55), 3),
                    duplicate_reason="Identical business need for AP invoice automation - already covered by DMD-0001" if is_dup else None,
                    agent_analysis=(
                        "The demand titled '{}' shares a similarity score of 91% with DMD-0001 (Automated Accounts Payable Processing System). "
                        "Both demands address the same core business problem of manual invoice processing in the Finance department. "
                        "The requested solution, scope, and expected outcomes are functionally identical. "
                        "Recommend merging with existing demand DMD-0001 and adding the requestor as a stakeholder.".format(data["title"])
                        if is_dup else
                        "Analysis of {} existing demands found no true duplicates. The top similar demand scored {:.0%} similarity, "
                        "which is below the duplicate threshold. This demand addresses a unique business need and should proceed for DPI scoring.".format(
                            random.randint(3, 12), random.uniform(0.3, 0.55)
                        )
                    ),
                    similar_demands=[]
                )
                db.add(dedup)

            # Add DPI score for scored+ demands
            if status in ["Scored", "BRD Generated", "Approved", "Rejected"]:
                sa = round(random.uniform(5.5, 9.5), 1)
                fv = round(random.uniform(5.0, 9.0), 1)
                ri = round(random.uniform(5.0, 9.5), 1)
                ug = round(random.uniform(4.5, 9.0), 1)
                rf = round(random.uniform(4.0, 8.5), 1)
                tf = round(random.uniform(4.5, 8.5), 1)

                weighted = (sa * 0.25 + fv * 0.20 + ri * 0.20 + ug * 0.15 + rf * 0.10 + tf * 0.10) * 10
                dpi_val = round(weighted, 2)

                if dpi_val >= 75:
                    category = "Tier 1 - Priority"
                    action = "Fast-track" if dpi_val >= 85 else "Approve"
                elif dpi_val >= 45:
                    category = "Tier 2 - Standard"
                    action = "Approve"
                else:
                    category = "Tier 3 - Deferred"
                    action = "Defer" if dpi_val >= 30 else "Reject"

                dpi = DPIScore(
                    demand_id=demand.id,
                    strategic_alignment=sa,
                    financial_value=fv,
                    risk_impact=ri,
                    urgency=ug,
                    resource_feasibility=rf,
                    technical_feasibility=tf,
                    dpi_score=dpi_val,
                    dpi_category=category,
                    strategic_alignment_rationale=f"This demand demonstrates strong alignment with digital transformation strategy and operational excellence goals in the {data['department']} domain.",
                    financial_value_rationale=f"Estimated budget of ${data['estimated_budget']:,.0f} with projected ROI based on operational savings and efficiency gains.",
                    risk_impact_rationale=f"Failure to address this demand poses moderate to high operational and reputational risk.",
                    urgency_rationale="Timeline-driven by operational needs and competitive market dynamics.",
                    resource_feasibility_rationale=f"Estimated {data['estimated_effort_days']} days effort is achievable with current team capacity and available vendor support.",
                    technical_feasibility_rationale="Solution leverages proven technology components with manageable integration complexity.",
                    suggested_action=action,
                    suggested_action_rationale=f"Based on DPI score of {dpi_val:.1f}/100 ({category}), the recommended action is {action}.",
                    agent_summary=f"The demand '{data['title']}' scores {dpi_val:.1f}/100 on the DPI. "
                                   f"Key strengths: strategic alignment ({sa}/10) and financial value ({fv}/10). "
                                   f"Recommended action: {action}."
                )
                db.add(dpi)

        db.commit()
        print(f"Successfully seeded {len(DEMANDS_DATA)} demands.")

        # Print summary
        from sqlalchemy import func
        total = db.query(func.count(Demand.id)).scalar()
        scored = db.query(func.count(DPIScore.id)).scalar()
        print(f"Database summary: {total} demands, {scored} with DPI scores")

    except Exception as e:
        db.rollback()
        print(f"Error seeding data: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("Seeding ITDM database with synthetic data...")
    seed_database()
    print("Done!")

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# Forward-declare simple nested summaries used inside DemandOut
class DeduplicationSummary(BaseModel):
    is_duplicate: bool
    duplicate_of_demand_id: Optional[str] = None
    similarity_score: Optional[float] = None
    agent_analysis: Optional[str] = None

    class Config:
        from_attributes = True


class DPIScoreSummary(BaseModel):
    dpi_score: Optional[float] = None
    dpi_category: Optional[str] = None
    strategic_alignment: Optional[float] = None
    financial_value: Optional[float] = None
    risk_impact: Optional[float] = None
    urgency: Optional[float] = None
    resource_feasibility: Optional[float] = None
    technical_feasibility: Optional[float] = None
    suggested_action: Optional[str] = None
    agent_summary: Optional[str] = None
    strategic_alignment_rationale: Optional[str] = None
    financial_value_rationale: Optional[str] = None
    risk_impact_rationale: Optional[str] = None
    urgency_rationale: Optional[str] = None
    resource_feasibility_rationale: Optional[str] = None
    technical_feasibility_rationale: Optional[str] = None
    suggested_action_rationale: Optional[str] = None
    scored_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class BRDSummary(BaseModel):
    brd_id: str
    version: str
    status: str
    executive_summary: Optional[str] = None
    business_objectives: Optional[str] = None
    project_scope: Optional[str] = None
    out_of_scope: Optional[str] = None
    stakeholders: Optional[str] = None
    functional_requirements: Optional[str] = None
    non_functional_requirements: Optional[str] = None
    business_rules: Optional[str] = None
    assumptions_constraints: Optional[str] = None
    risks_mitigation: Optional[str] = None
    success_metrics: Optional[str] = None
    implementation_timeline: Optional[str] = None
    budget_estimate: Optional[str] = None
    approvals: Optional[str] = None
    generated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ─── Demand Schemas ───────────────────────────────────────────────────────────

class DemandCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=255)
    description: str = Field(..., min_length=20)
    requestor_name: str
    requestor_email: str
    department: str
    business_unit: Optional[str] = None
    project_type: Optional[str] = None
    estimated_budget: Optional[float] = None
    estimated_effort_days: Optional[int] = None
    expected_start_date: Optional[str] = None
    expected_completion_date: Optional[str] = None
    business_problem: Optional[str] = None
    expected_outcome: Optional[str] = None
    affected_users: Optional[int] = None


class DemandOut(BaseModel):
    id: int
    demand_id: str
    title: str
    description: str
    requestor_name: str
    requestor_email: str
    department: str
    business_unit: Optional[str]
    project_type: Optional[str]
    estimated_budget: Optional[float]
    estimated_effort_days: Optional[int]
    expected_start_date: Optional[str]
    expected_completion_date: Optional[str]
    business_problem: Optional[str]
    expected_outcome: Optional[str]
    affected_users: Optional[int]
    status: str
    priority: Optional[str]
    submitted_at: Optional[datetime]
    updated_at: Optional[datetime]
    dedup_result: Optional[DeduplicationSummary] = None
    dpi_score: Optional[DPIScoreSummary] = None
    brd: Optional[BRDSummary] = None

    class Config:
        from_attributes = True


class DemandSummary(BaseModel):
    id: int
    demand_id: str
    title: str
    department: str
    status: str
    priority: Optional[str]
    submitted_at: Optional[datetime]
    requestor_name: str

    class Config:
        from_attributes = True


# ─── Deduplication Schemas ────────────────────────────────────────────────────

class DeduplicationRequest(BaseModel):
    demand_id: int


class SimilarDemand(BaseModel):
    demand_id: str
    title: str
    similarity_score: float
    department: str
    status: str


class DeduplicationResultOut(BaseModel):
    id: int
    demand_id: int
    is_duplicate: bool
    duplicate_of_demand_id: Optional[str]
    similarity_score: Optional[float]
    duplicate_reason: Optional[str]
    agent_analysis: str
    similar_demands: Optional[List[Dict]]
    reviewed_at: Optional[datetime]

    class Config:
        from_attributes = True


# ─── DPI Scoring Schemas ──────────────────────────────────────────────────────

class DPIScoringRequest(BaseModel):
    demand_id: int


class DPIScoreOut(BaseModel):
    id: int
    demand_id: int
    strategic_alignment: Optional[float]
    financial_value: Optional[float]
    risk_impact: Optional[float]
    urgency: Optional[float]
    resource_feasibility: Optional[float]
    technical_feasibility: Optional[float]
    dpi_score: Optional[float]
    dpi_category: Optional[str]
    strategic_alignment_rationale: Optional[str]
    financial_value_rationale: Optional[str]
    risk_impact_rationale: Optional[str]
    urgency_rationale: Optional[str]
    resource_feasibility_rationale: Optional[str]
    technical_feasibility_rationale: Optional[str]
    suggested_action: Optional[str]
    suggested_action_rationale: Optional[str]
    agent_summary: Optional[str]
    scored_at: Optional[datetime]

    class Config:
        from_attributes = True


# ─── BRD Schemas ──────────────────────────────────────────────────────────────

class BRDGenerateRequest(BaseModel):
    demand_id: int


class BRDOut(BaseModel):
    id: int
    demand_id: int
    brd_id: str
    version: str
    status: str
    executive_summary: Optional[str]
    business_objectives: Optional[str]
    project_scope: Optional[str]
    out_of_scope: Optional[str]
    stakeholders: Optional[str]
    functional_requirements: Optional[str]
    non_functional_requirements: Optional[str]
    business_rules: Optional[str]
    assumptions_constraints: Optional[str]
    risks_mitigation: Optional[str]
    success_metrics: Optional[str]
    implementation_timeline: Optional[str]
    budget_estimate: Optional[str]
    approvals: Optional[str]
    generated_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


# ─── Dashboard Schemas ────────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    total_demands: int
    new_demands: int
    duplicate_demands: int
    scored_demands: int
    brd_generated: int
    approved_demands: int
    rejected_demands: int
    avg_dpi_score: Optional[float]
    by_department: Dict[str, int]
    by_status: Dict[str, int]
    by_priority: Dict[str, int]
    recent_demands: List[DemandSummary]

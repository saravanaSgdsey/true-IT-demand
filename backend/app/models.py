from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Demand(Base):
    __tablename__ = "demands"

    id = Column(Integer, primary_key=True, index=True)
    demand_id = Column(String(20), unique=True, index=True, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    requestor_name = Column(String(100), nullable=False)
    requestor_email = Column(String(150), nullable=False)
    department = Column(String(100), nullable=False)
    business_unit = Column(String(100), nullable=True)
    project_type = Column(String(50), nullable=True)  # New System, Enhancement, Integration, Compliance, Infrastructure
    estimated_budget = Column(Float, nullable=True)
    estimated_effort_days = Column(Integer, nullable=True)
    expected_start_date = Column(String(20), nullable=True)
    expected_completion_date = Column(String(20), nullable=True)
    business_problem = Column(Text, nullable=True)
    expected_outcome = Column(Text, nullable=True)
    affected_users = Column(Integer, nullable=True)
    status = Column(String(30), default="New")  # New, Duplicate, Under Review, Scored, BRD Generated, Approved, Rejected
    priority = Column(String(20), nullable=True)  # Critical, High, Medium, Low
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    embedding_vector = Column(Text, nullable=True)  # JSON serialized vector

    # Relationships
    dedup_result = relationship("DeduplicationResult", back_populates="demand", uselist=False)
    dpi_score = relationship("DPIScore", back_populates="demand", uselist=False)
    brd = relationship("BRD", back_populates="demand", uselist=False)


class DeduplicationResult(Base):
    __tablename__ = "deduplication_results"

    id = Column(Integer, primary_key=True, index=True)
    demand_id = Column(Integer, ForeignKey("demands.id"), unique=True, nullable=False)
    is_duplicate = Column(Boolean, default=False)
    duplicate_of_demand_id = Column(String(20), nullable=True)
    similarity_score = Column(Float, nullable=True)  # 0-1
    duplicate_reason = Column(Text, nullable=True)
    agent_analysis = Column(Text, nullable=True)
    similar_demands = Column(JSON, nullable=True)  # list of {demand_id, similarity, title}
    reviewed_at = Column(DateTime(timezone=True), server_default=func.now())

    demand = relationship("Demand", back_populates="dedup_result")


class DPIScore(Base):
    __tablename__ = "dpi_scores"

    id = Column(Integer, primary_key=True, index=True)
    demand_id = Column(Integer, ForeignKey("demands.id"), unique=True, nullable=False)

    # Six DPI Dimensions (each scored 1-10)
    strategic_alignment = Column(Float, nullable=True)        # Dimension 1
    financial_value = Column(Float, nullable=True)            # Dimension 2
    risk_impact = Column(Float, nullable=True)                # Dimension 3
    urgency = Column(Float, nullable=True)                    # Dimension 4
    resource_feasibility = Column(Float, nullable=True)       # Dimension 5
    technical_feasibility = Column(Float, nullable=True)      # Dimension 6

    # Dimension weights (default equal weighting)
    strategic_alignment_weight = Column(Float, default=0.25)
    financial_value_weight = Column(Float, default=0.20)
    risk_impact_weight = Column(Float, default=0.20)
    urgency_weight = Column(Float, default=0.15)
    resource_feasibility_weight = Column(Float, default=0.10)
    technical_feasibility_weight = Column(Float, default=0.10)

    # Computed overall score
    dpi_score = Column(Float, nullable=True)  # 0-100 weighted score
    dpi_category = Column(String(20), nullable=True)  # Tier 1, Tier 2, Tier 3

    # AI reasoning per dimension
    strategic_alignment_rationale = Column(Text, nullable=True)
    financial_value_rationale = Column(Text, nullable=True)
    risk_impact_rationale = Column(Text, nullable=True)
    urgency_rationale = Column(Text, nullable=True)
    resource_feasibility_rationale = Column(Text, nullable=True)
    technical_feasibility_rationale = Column(Text, nullable=True)

    suggested_action = Column(String(50), nullable=True)  # Approve, Defer, Reject, Escalate, Fast-track
    suggested_action_rationale = Column(Text, nullable=True)
    agent_summary = Column(Text, nullable=True)
    scored_at = Column(DateTime(timezone=True), server_default=func.now())

    demand = relationship("Demand", back_populates="dpi_score")


class BRD(Base):
    __tablename__ = "brds"

    id = Column(Integer, primary_key=True, index=True)
    demand_id = Column(Integer, ForeignKey("demands.id"), unique=True, nullable=False)
    brd_id = Column(String(20), unique=True, index=True)
    version = Column(String(10), default="1.0")
    status = Column(String(20), default="Draft")  # Draft, Under Review, Approved, Rejected

    # BRD Sections (stored as rich text/markdown)
    executive_summary = Column(Text, nullable=True)
    business_objectives = Column(Text, nullable=True)
    project_scope = Column(Text, nullable=True)
    out_of_scope = Column(Text, nullable=True)
    stakeholders = Column(Text, nullable=True)
    functional_requirements = Column(Text, nullable=True)
    non_functional_requirements = Column(Text, nullable=True)
    business_rules = Column(Text, nullable=True)
    assumptions_constraints = Column(Text, nullable=True)
    risks_mitigation = Column(Text, nullable=True)
    success_metrics = Column(Text, nullable=True)
    implementation_timeline = Column(Text, nullable=True)
    budget_estimate = Column(Text, nullable=True)
    approvals = Column(Text, nullable=True)

    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    demand = relationship("Demand", back_populates="brd")

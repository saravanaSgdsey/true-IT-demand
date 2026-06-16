from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Demand, BRD, DPIScore
from app.schemas import BRDGenerateRequest, BRDOut
from app.agents.brd_generator_agent import BRDGeneratorAgent
from sqlalchemy import func

router = APIRouter(prefix="/brd", tags=["BRD Generator"])
agent = BRDGeneratorAgent()


def generate_brd_id(db: Session) -> str:
    count = db.query(func.count(BRD.id)).scalar()
    return f"BRD-{str(count + 1).zfill(4)}"


@router.post("/generate/{demand_id}", response_model=BRDOut)
def generate_brd(demand_id: str, db: Session = Depends(get_db)):
    """Generate BRD for a scored demand."""
    demand = db.query(Demand).filter(Demand.demand_id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail=f"Demand {demand_id} not found")

    if demand.status not in ["Scored", "BRD Generated", "Approved"]:
        raise HTTPException(
            status_code=400,
            detail="Demand must be scored before generating a BRD. Run DPI scoring first."
        )

    demand_dict = {
        "demand_id": demand.demand_id,
        "title": demand.title,
        "description": demand.description,
        "department": demand.department,
        "business_unit": demand.business_unit,
        "project_type": demand.project_type,
        "business_problem": demand.business_problem or "",
        "expected_outcome": demand.expected_outcome or "",
        "estimated_budget": demand.estimated_budget or 0,
        "estimated_effort_days": demand.estimated_effort_days or 90,
        "affected_users": demand.affected_users or 0,
        "requestor_name": demand.requestor_name,
        "expected_start_date": demand.expected_start_date,
        "expected_completion_date": demand.expected_completion_date
    }

    dpi_dict = {}
    if demand.dpi_score:
        s = demand.dpi_score
        dpi_dict = {
            "dpi_score": s.dpi_score,
            "dpi_category": s.dpi_category,
            "strategic_alignment": s.strategic_alignment,
            "financial_value": s.financial_value,
            "risk_impact": s.risk_impact,
            "urgency": s.urgency,
            "resource_feasibility": s.resource_feasibility,
            "technical_feasibility": s.technical_feasibility,
            "suggested_action": s.suggested_action,
            "agent_summary": s.agent_summary
        }

    brd_content = agent.run(demand_dict, dpi_dict)

    # Update demand status
    demand.status = "BRD Generated"

    # Upsert BRD
    existing = db.query(BRD).filter(BRD.demand_id == demand.id).first()
    if existing:
        for key, val in brd_content.items():
            setattr(existing, key, val)
        db_brd = existing
    else:
        brd_id = generate_brd_id(db)
        db_brd = BRD(
            demand_id=demand.id,
            brd_id=brd_id,
            **brd_content
        )
        db.add(db_brd)

    db.commit()
    db.refresh(db_brd)
    return db_brd


@router.get("/result/{demand_id}", response_model=BRDOut)
def get_brd(demand_id: str, db: Session = Depends(get_db)):
    """Get the BRD for a demand."""
    demand = db.query(Demand).filter(Demand.demand_id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail=f"Demand {demand_id} not found")
    if not demand.brd:
        raise HTTPException(status_code=404, detail="No BRD found. Generate one first.")
    return demand.brd


@router.get("/pending", response_model=List[dict])
def get_pending_brd(db: Session = Depends(get_db)):
    """Get demands ready for BRD generation (scored but no BRD yet)."""
    demands = db.query(Demand).filter(Demand.status == "Scored").all()
    return [
        {
            "demand_id": d.demand_id,
            "title": d.title,
            "department": d.department,
            "priority": d.priority,
            "dpi_score": d.dpi_score.dpi_score if d.dpi_score else None
        }
        for d in demands
    ]


@router.patch("/{brd_id}/status")
def update_brd_status(brd_id: str, status: str, db: Session = Depends(get_db)):
    """Update BRD status (Draft, Under Review, Approved, Rejected)."""
    brd = db.query(BRD).filter(BRD.brd_id == brd_id).first()
    if not brd:
        raise HTTPException(status_code=404, detail=f"BRD {brd_id} not found")
    valid = ["Draft", "Under Review", "Approved", "Rejected"]
    if status not in valid:
        raise HTTPException(status_code=400, detail=f"Status must be one of: {valid}")
    brd.status = status
    if status == "Approved":
        brd.demand.status = "Approved"
    db.commit()
    return {"message": f"BRD {brd_id} status updated to {status}"}

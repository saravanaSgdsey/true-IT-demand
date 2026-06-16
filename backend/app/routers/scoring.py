from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Demand, DPIScore
from app.schemas import DPIScoringRequest, DPIScoreOut
from app.agents.dpi_scoring_agent import DPIScoringAgent

router = APIRouter(prefix="/scoring", tags=["DPI Scoring"])
agent = DPIScoringAgent()


@router.post("/score/{demand_id}", response_model=DPIScoreOut)
def score_demand(demand_id: str, db: Session = Depends(get_db)):
    """Run DPI scoring on a demand."""
    demand = db.query(Demand).filter(Demand.demand_id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail=f"Demand {demand_id} not found")

    if demand.status == "Duplicate":
        raise HTTPException(status_code=400, detail="Cannot score a duplicate demand.")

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
    }

    result = agent.run(demand_dict)

    # Determine priority from DPI score
    score = result["dpi_score"]
    if score >= 75:
        demand.priority = "Critical"
    elif score >= 55:
        demand.priority = "High"
    elif score >= 35:
        demand.priority = "Medium"
    else:
        demand.priority = "Low"

    demand.status = "Scored"

    # Upsert DPI score
    existing = db.query(DPIScore).filter(DPIScore.demand_id == demand.id).first()
    if existing:
        for key, val in result.items():
            setattr(existing, key, val)
        db_score = existing
    else:
        db_score = DPIScore(demand_id=demand.id, **result)
        db.add(db_score)

    db.commit()
    db.refresh(db_score)
    return db_score


@router.get("/result/{demand_id}", response_model=DPIScoreOut)
def get_score(demand_id: str, db: Session = Depends(get_db)):
    """Get DPI score for a demand."""
    demand = db.query(Demand).filter(Demand.demand_id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail=f"Demand {demand_id} not found")
    if not demand.dpi_score:
        raise HTTPException(status_code=404, detail="No DPI score found. Run scoring first.")
    return demand.dpi_score


@router.get("/pending", response_model=List[dict])
def get_pending_scoring(db: Session = Depends(get_db)):
    """Get demands ready for DPI scoring (deduplication done, not yet scored)."""
    demands = db.query(Demand).filter(Demand.status == "Under Review").all()
    return [
        {"demand_id": d.demand_id, "title": d.title, "department": d.department, "submitted_at": str(d.submitted_at)}
        for d in demands
    ]


@router.get("/leaderboard", response_model=List[dict])
def get_dpi_leaderboard(db: Session = Depends(get_db)):
    """Get demands ranked by DPI score."""
    scores = (
        db.query(Demand, DPIScore)
        .join(DPIScore, Demand.id == DPIScore.demand_id)
        .order_by(DPIScore.dpi_score.desc())
        .limit(20)
        .all()
    )
    return [
        {
            "demand_id": d.demand_id,
            "title": d.title,
            "department": d.department,
            "dpi_score": s.dpi_score,
            "dpi_category": s.dpi_category,
            "suggested_action": s.suggested_action,
            "priority": d.priority,
            "status": d.status
        }
        for d, s in scores
    ]

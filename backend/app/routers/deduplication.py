from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Demand, DeduplicationResult
from app.schemas import DeduplicationRequest, DeduplicationResultOut
from app.agents.deduplication_agent import DeduplicationAgent
import json

router = APIRouter(prefix="/deduplication", tags=["Deduplication"])
agent = DeduplicationAgent()


@router.post("/analyze/{demand_id}", response_model=DeduplicationResultOut)
def run_deduplication(demand_id: str, db: Session = Depends(get_db)):
    """Run deduplication analysis on a specific demand."""
    demand = db.query(Demand).filter(Demand.demand_id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail=f"Demand {demand_id} not found")

    # Fetch all other existing demands for comparison
    existing = db.query(Demand).filter(
        Demand.id != demand.id,
        Demand.status != "Duplicate"
    ).all()

    existing_list = [
        {
            "id": d.id,
            "demand_id": d.demand_id,
            "title": d.title,
            "description": d.description,
            "department": d.department,
            "business_problem": d.business_problem or "",
            "expected_outcome": d.expected_outcome or "",
            "status": d.status,
            "embedding_vector": d.embedding_vector
        }
        for d in existing
    ]

    new_demand_dict = {
        "demand_id": demand.demand_id,
        "title": demand.title,
        "description": demand.description,
        "department": demand.department,
        "business_problem": demand.business_problem or "",
        "expected_outcome": demand.expected_outcome or ""
    }

    # Run the agent
    result = agent.run(new_demand_dict, existing_list)

    # Save embedding vector on demand
    demand.embedding_vector = result.pop("embedding_vector", None)

    # Determine new status
    if result["is_duplicate"]:
        demand.status = "Duplicate"
    else:
        demand.status = "Under Review"

    # Upsert deduplication result
    existing_result = db.query(DeduplicationResult).filter(
        DeduplicationResult.demand_id == demand.id
    ).first()

    if existing_result:
        for key, val in result.items():
            if key != "recommendation":
                setattr(existing_result, key, val)
        db_result = existing_result
    else:
        db_result = DeduplicationResult(
            demand_id=demand.id,
            is_duplicate=result["is_duplicate"],
            duplicate_of_demand_id=result.get("duplicate_of_demand_id"),
            similarity_score=result.get("similarity_score"),
            duplicate_reason=result.get("duplicate_reason"),
            agent_analysis=result.get("agent_analysis"),
            similar_demands=result.get("similar_demands", [])
        )
        db.add(db_result)

    db.commit()
    db.refresh(db_result)
    return db_result


@router.get("/result/{demand_id}", response_model=DeduplicationResultOut)
def get_dedup_result(demand_id: str, db: Session = Depends(get_db)):
    """Get deduplication result for a demand."""
    demand = db.query(Demand).filter(Demand.demand_id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail=f"Demand {demand_id} not found")
    if not demand.dedup_result:
        raise HTTPException(status_code=404, detail="No deduplication result found. Run analysis first.")
    return demand.dedup_result


@router.get("/pending", response_model=List[dict])
def get_pending_deduplication(db: Session = Depends(get_db)):
    """Get demands that need deduplication analysis."""
    demands = db.query(Demand).filter(Demand.status == "New").all()
    return [
        {"demand_id": d.demand_id, "title": d.title, "department": d.department, "submitted_at": str(d.submitted_at)}
        for d in demands
    ]

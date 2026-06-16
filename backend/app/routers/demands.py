from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from app.database import get_db
from app.models import Demand, DeduplicationResult, DPIScore, BRD
from app.schemas import DemandCreate, DemandOut, DemandSummary, DashboardStats
import random
import string
from datetime import datetime

router = APIRouter(prefix="/demands", tags=["Demands"])


def generate_demand_id(db: Session) -> str:
    count = db.query(func.count(Demand.id)).scalar()
    return f"DMD-{str(count + 1).zfill(4)}"


@router.post("/", response_model=DemandOut, status_code=201)
def create_demand(demand: DemandCreate, db: Session = Depends(get_db)):
    demand_id = generate_demand_id(db)
    db_demand = Demand(
        demand_id=demand_id,
        **demand.model_dump()
    )
    db.add(db_demand)
    db.commit()
    db.refresh(db_demand)
    return db_demand


@router.get("/", response_model=List[DemandOut])
def list_demands(
    status: Optional[str] = Query(None),
    department: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(Demand)
    if status:
        query = query.filter(Demand.status == status)
    if department:
        query = query.filter(Demand.department == department)
    return query.order_by(Demand.submitted_at.desc()).offset(skip).limit(limit).all()


@router.get("/dashboard", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    total = db.query(func.count(Demand.id)).scalar()
    by_status = {}
    status_results = db.query(Demand.status, func.count(Demand.id)).group_by(Demand.status).all()
    for status, count in status_results:
        by_status[status] = count

    by_dept = {}
    dept_results = db.query(Demand.department, func.count(Demand.id)).group_by(Demand.department).all()
    for dept, count in dept_results:
        by_dept[dept] = count

    by_priority = {}
    priority_results = db.query(Demand.priority, func.count(Demand.id)).group_by(Demand.priority).all()
    for priority, count in priority_results:
        if priority:
            by_priority[priority] = count

    avg_score_result = db.query(func.avg(DPIScore.dpi_score)).scalar()

    recent = db.query(Demand).order_by(Demand.submitted_at.desc()).limit(8).all()

    return DashboardStats(
        total_demands=total,
        new_demands=by_status.get("New", 0),
        duplicate_demands=by_status.get("Duplicate", 0),
        scored_demands=by_status.get("Scored", 0) + by_status.get("BRD Generated", 0) + by_status.get("Approved", 0),
        brd_generated=by_status.get("BRD Generated", 0),
        approved_demands=by_status.get("Approved", 0),
        rejected_demands=by_status.get("Rejected", 0),
        avg_dpi_score=round(avg_score_result, 1) if avg_score_result else None,
        by_department=by_dept,
        by_status=by_status,
        by_priority=by_priority,
        recent_demands=recent
    )


@router.get("/{demand_id}", response_model=DemandOut)
def get_demand(demand_id: str, db: Session = Depends(get_db)):
    demand = db.query(Demand).filter(Demand.demand_id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail=f"Demand {demand_id} not found")
    return demand


@router.delete("/{demand_id}", status_code=204)
def delete_demand(demand_id: str, db: Session = Depends(get_db)):
    demand = db.query(Demand).filter(Demand.demand_id == demand_id).first()
    if not demand:
        raise HTTPException(status_code=404, detail=f"Demand {demand_id} not found")
    db.delete(demand)
    db.commit()

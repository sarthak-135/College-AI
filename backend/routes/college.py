from fastapi import APIRouter, Query, Depends
from typing import Optional
from sqlalchemy.orm import Session
from backend.database.db import get_db
from backend.database.models import College as CollegeModel

router = APIRouter(tags=["Colleges"])


@router.get("/")
def list_colleges(db: Session = Depends(get_db)):
    colleges = db.query(CollegeModel).all()
    return [c.to_dict() for c in colleges]


@router.get("/search")
def search_colleges(
    state: Optional[str] = Query(None),
    max_fees: Optional[float] = Query(None),
    stream: Optional[str] = Query(None),
    course: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    results = db.query(CollegeModel).all()

    if state:
        results = [c for c in results if c.state.lower() == state.lower()]
    if max_fees:
        results = [c for c in results if c.annual_fees <= max_fees]
    if stream:
        results = [c for c in results if stream in c.streams_accepted]
    if course:
        results = [c for c in results if any(course.lower() in co.lower() for co in c.courses_offered)]

    return [c.to_dict() for c in results]


@router.get("/{college_id}")
def get_college(college_id: int, db: Session = Depends(get_db)):
    college = db.query(CollegeModel).filter(CollegeModel.id == college_id).first()
    if not college:
        return {"error": "College not found"}
    return college.to_dict()

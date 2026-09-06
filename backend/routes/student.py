from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database.db import get_db
from backend.models.student import StudentProfile

router = APIRouter(tags=["Student"])


@router.post("/profile")
def create_profile(profile: StudentProfile, db: Session = Depends(get_db)):
    return {"message": "Profile received successfully", "profile": profile}

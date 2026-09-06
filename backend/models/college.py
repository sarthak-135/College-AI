from pydantic import BaseModel
from typing import List, Optional


class CommunityInsightResponse(BaseModel):
    placements: str
    hostel_life: str
    faculty_feedback: str
    general_reviews: str
    harsh_truths: Optional[str] = None


class CollegeResponse(BaseModel):
    id: int
    name: str
    location: str
    state: str
    annual_fees: float
    courses_offered: List[str]
    streams_accepted: List[str]
    exam_cutoffs: dict
    official_website: str
    ranking: Optional[int] = None
    community_insights: Optional[CommunityInsightResponse] = None
    match_score: Optional[float] = None


class CollegeCreate(BaseModel):
    name: str
    location: str
    state: str
    annual_fees: float
    courses_offered: List[str]
    streams_accepted: List[str]
    exam_cutoffs: dict
    official_website: str
    ranking: Optional[int] = None
    community_insights: Optional[CommunityInsightResponse] = None

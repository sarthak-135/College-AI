from pydantic import BaseModel
from typing import List


class ExamRank(BaseModel):
    exam_name: str
    rank_or_score: float
    input_type: str


class StudentProfile(BaseModel):
    hsc_percentage: float
    stream: str
    selected_branches: List[str]
    exam_ranks: List[ExamRank]
    preferred_locations: List[str]
    annual_budget: float

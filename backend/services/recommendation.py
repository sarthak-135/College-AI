import re
from typing import List, Optional
from sqlalchemy.orm import Session
from backend.models.student import StudentProfile
from backend.database.models import College as CollegeModel
from backend.data.constants import BRANCHES_BY_STREAM, EXAM_INPUT_TYPES
from backend.services.web_scraper import branch_matches

def is_hsc_eligible(hsc_percentage: float, college_name: str) -> bool:
    patterns = [r'\bIIT\b', r'\bNIT\b', r'\bIIIT\b', r'\bGFTI\b',
                r'NATIONAL INSTITUTE OF TECHNOLOGY',
                r'INDIAN INSTITUTE OF TECHNOLOGY',
                r'INDIAN INSTITUTE OF INFORMATION TECHNOLOGY']
    name = college_name.upper()
    if any(re.search(p, name) for p in patterns):
        return hsc_percentage >= 75.0
    return True


def filter_courses_by_stream(courses: list, stream: str) -> list:
    allowed = BRANCHES_BY_STREAM.get(stream, [])
    return [c for c in courses if c in allowed]


def get_expected_cutoff_type(exam_name: str) -> Optional[str]:
    """Return the type of cutoff expected for this exam (rank/percentile/score)."""
    return EXAM_INPUT_TYPES.get(exam_name)


def calculate_match_score(profile: StudentProfile, college: dict) -> float:
    score = 0.0

    # 1. Location match (weight: 20)
    if college["state"] in profile.preferred_locations:
        score += 20

    # 2. Budget match (weight: 25)
    if college["annual_fees"] <= profile.annual_budget:
        score += 25
    elif college["annual_fees"] <= profile.annual_budget * 1.2:
        score += 10

    # 3. Branch match (weight: 25)
    allowed_courses = filter_courses_by_stream(college["courses_offered"], profile.stream)
    if branch_matches(profile.selected_branches, allowed_courses):
        score += 25

    # 4. Exam rank/cutoff match (weight: 30)
    exam_score = 0.0
    exam_count = 0
    for exam_rank in profile.exam_ranks:
        exam_name = exam_rank.exam_name
        if exam_name not in college["exam_cutoffs"]:
            continue

        cutoff = college["exam_cutoffs"][exam_name]
        user_val = exam_rank.rank_or_score
        input_type = exam_rank.input_type
        expected_type = get_expected_cutoff_type(exam_name)

        # Only compare when input type matches the cutoff's expected type.
        # e.g., JEE Main cutoff is a rank (50000), so percentile input (88.7) should not match.
        if input_type != expected_type:
            continue

        if input_type == "rank":
            if user_val <= cutoff:
                exam_score += 1
            elif user_val <= cutoff * 1.15:
                exam_score += 0.5
        else:
            if user_val >= cutoff:
                exam_score += 1
            elif user_val >= cutoff * 0.95:
                exam_score += 0.5
        exam_count += 1

    if exam_count > 0:
        score += (exam_score / exam_count) * 30

    return round((score / 100.0) * 100, 2)


def get_recommendations(profile: StudentProfile, db: Session) -> List[dict]:
    results = []
    colleges = db.query(CollegeModel).all()

    for college in colleges:
        if not is_hsc_eligible(profile.hsc_percentage, college.name):
            continue

        if profile.stream not in college.streams_accepted and "All" not in college.streams_accepted:
            continue

        if college.annual_fees > profile.annual_budget * 1.2:
            continue

        if college.state not in profile.preferred_locations:
            continue

        profile_exam_names = {e.exam_name for e in profile.exam_ranks}
        college_exam_names = set(college.exam_cutoffs.keys())
        if not profile_exam_names & college_exam_names:
            continue

        filtered_courses = filter_courses_by_stream(college.courses_offered, profile.stream)
        if not filtered_courses:
            continue

        college_copy = college.to_dict()
        college_copy["courses_offered"] = filtered_courses
        college_copy["match_score"] = calculate_match_score(profile, college_copy)
        results.append(college_copy)

    results.sort(key=lambda c: c["match_score"], reverse=True)
    return results

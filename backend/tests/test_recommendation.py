from backend.models.student import StudentProfile, ExamRank
from backend.services.recommendation import (
    is_hsc_eligible,
    filter_courses_by_stream,
    calculate_match_score,
)


def test_is_hsc_eligible_iit():
    assert is_hsc_eligible(80.0, "IIT Bombay") is True
    assert is_hsc_eligible(70.0, "IIT Bombay") is False


def test_is_hsc_eligible_non_iit():
    assert is_hsc_eligible(60.0, "VIT Vellore") is True
    assert is_hsc_eligible(40.0, "Amity University") is True


def test_is_hsc_eligible_boundary():
    assert is_hsc_eligible(75.0, "NIT Trichy") is True
    assert is_hsc_eligible(74.99, "NIT Trichy") is False


def test_filter_courses_by_stream_pcm():
    courses = ["Computer Science & Engineering (CSE)", "MBBS", "BBA"]
    result = filter_courses_by_stream(courses, "PCM")
    assert "Computer Science & Engineering (CSE)" in result
    assert "MBBS" not in result
    assert "BBA" not in result


def test_filter_courses_by_stream_empty():
    result = filter_courses_by_stream([], "PCM")
    assert result == []


def test_calculate_match_score_perfect():
    profile = StudentProfile(
        hsc_percentage=90.0,
        stream="PCM",
        selected_branches=["Computer Science & Engineering (CSE)"],
        exam_ranks=[ExamRank(exam_name="JEE Main", rank_or_score=500, input_type="rank")],
        preferred_locations=["Maharashtra"],
        annual_budget=500000,
    )
    college = {
        "state": "Maharashtra",
        "annual_fees": 230000,
        "courses_offered": ["Computer Science & Engineering (CSE)", "Mechanical Engineering"],
        "exam_cutoffs": {"JEE Main": 1000},
    }
    score = calculate_match_score(profile, college)
    assert score > 90.0


def test_calculate_match_score_no_match():
    profile = StudentProfile(
        hsc_percentage=90.0,
        stream="PCM",
        selected_branches=["MBBS"],
        exam_ranks=[ExamRank(exam_name="NEET UG", rank_or_score=100, input_type="rank")],
        preferred_locations=["Delhi"],
        annual_budget=50000,
    )
    college = {
        "state": "Maharashtra",
        "annual_fees": 230000,
        "courses_offered": ["Computer Science & Engineering (CSE)"],
        "exam_cutoffs": {"JEE Main": 1000},
    }
    score = calculate_match_score(profile, college)
    assert score == 0.0


def test_calculate_match_score_partial():
    profile = StudentProfile(
        hsc_percentage=90.0,
        stream="PCM",
        selected_branches=["Computer Science & Engineering (CSE)"],
        exam_ranks=[
            ExamRank(exam_name="JEE Main", rank_or_score=1000, input_type="rank"),
            ExamRank(exam_name="BITSAT", rank_or_score=200, input_type="score"),
        ],
        preferred_locations=["Maharashtra", "Karnataka"],
        annual_budget=300000,
    )
    college = {
        "state": "Maharashtra",
        "annual_fees": 230000,
        "courses_offered": ["Computer Science & Engineering (CSE)"],
        "exam_cutoffs": {"JEE Main": 500, "BITSAT": 300},
    }
    score = calculate_match_score(profile, college)
    # Location +20, Budget +25, Branch +25, Exam (JEE: over cutoff so 0, BITSAT: below cutoff so 0) -> 20+25+25+0 = 70
    assert 70.0 <= score < 85.0


def test_calculate_match_score_type_mismatch():
    """Percentile input against rank cutoff should NOT match (type mismatch)."""
    profile = StudentProfile(
        hsc_percentage=90.0,
        stream="PCM",
        selected_branches=["Computer Science & Engineering (CSE)"],
        exam_ranks=[ExamRank(exam_name="JEE Main", rank_or_score=88.7, input_type="percentile")],
        preferred_locations=["Maharashtra"],
        annual_budget=500000,
    )
    college = {
        "state": "Maharashtra",
        "annual_fees": 230000,
        "courses_offered": ["Computer Science & Engineering (CSE)"],
        "exam_cutoffs": {"JEE Main": 50000},
    }
    score = calculate_match_score(profile, college)
    # JEE Main expected type is "rank", student input is "percentile" → exam skipped
    # Score: Location(20) + Budget(25) + Branch(25) + Exam(0) = 70
    assert score == 70.0


def test_calculate_match_score_type_mismatch_only_exam():
    """Only exam differs, but type mismatch means no exam points."""
    profile = StudentProfile(
        hsc_percentage=90.0,
        stream="PCM",
        selected_branches=["Computer Science & Engineering (CSE)"],
        exam_ranks=[ExamRank(exam_name="JEE Main", rank_or_score=88.7, input_type="percentile")],
        preferred_locations=["Delhi"],
        annual_budget=50000,
    )
    college = {
        "state": "Delhi",
        "annual_fees": 500000,
        "courses_offered": ["Computer Science & Engineering (CSE)"],
        "exam_cutoffs": {"JEE Main": 50000},
    }
    score = calculate_match_score(profile, college)
    # Location(20) + Budget(0) + Branch(25) + Exam(0) = 45
    assert score == 45.0

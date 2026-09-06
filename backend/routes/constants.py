from fastapi import APIRouter
from backend.data.constants import (
    STREAMS, BRANCHES_BY_STREAM, EXAMS_BY_STREAM,
    EXAM_INPUT_TYPES, INDIAN_STATES,
)

router = APIRouter(tags=["Constants"])


@router.get("/constants")
def get_constants():
    return {
        "streams": STREAMS,
        "branches_by_stream": BRANCHES_BY_STREAM,
        "exams_by_stream": EXAMS_BY_STREAM,
        "exam_input_types": EXAM_INPUT_TYPES,
        "indian_states": INDIAN_STATES,
    }

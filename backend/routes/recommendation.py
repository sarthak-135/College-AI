from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database.db import get_db
from backend.models.student import StudentProfile
from backend.services.recommendation import get_recommendations, is_hsc_eligible, calculate_match_score
from backend.services.web_scraper import scrape_all_sources
from backend.services.cache import get_cached_result, set_cached_result

router = APIRouter(tags=["Recommendations"])


@router.post("/")
def recommend_colleges(profile: StudentProfile, db: Session = Depends(get_db)):
    profile_json_str = profile.model_dump_json() if hasattr(profile, "model_dump_json") else profile.json()
    profile_dict = profile.model_dump() if hasattr(profile, "model_dump") else profile.dict()

    cached = get_cached_result(profile_json_str)
    if cached is not None:
        return {"total": len(cached), "colleges": cached, "cached": True, "source": "cache"}

    # 1. Try Career360 + Shiksha + CollegePravesh web scrape (cross-referenced)
    try:
        colleges = scrape_all_sources(profile_dict)
        if colleges:
            filtered = []
            for c in colleges:
                if not is_hsc_eligible(profile.hsc_percentage, c["name"]):
                    continue
                c["match_score"] = calculate_match_score(profile, c)
                filtered.append(c)
            filtered.sort(key=lambda x: x["match_score"], reverse=True)
            if filtered:
                set_cached_result(profile_json_str, filtered)
                return {"total": len(filtered), "colleges": filtered, "cached": False, "source": "careers360"}
    except Exception:
        pass

    # 2. Fall back to local database
    colleges = get_recommendations(profile, db)
    set_cached_result(profile_json_str, colleges)
    return {"total": len(colleges), "colleges": colleges, "cached": False, "source": "database"}

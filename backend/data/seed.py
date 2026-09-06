"""Seed the database with college data from JSON."""
import json
import os
from typing import Optional

from sqlalchemy.orm import Session

from backend.database.db import SessionLocal, init_db
from backend.database.models import College, CommunityInsight


def seed_database(json_path: Optional[str] = None, db: Optional[Session] = None) -> int:
    if json_path is None:
        json_path = os.path.join(os.path.dirname(__file__), "colleges_seed.json")

    with open(json_path, encoding="utf-8") as f:
        colleges_data = json.load(f)

    if db is None:
        init_db()
        db = SessionLocal()
        close_session = True
    else:
        close_session = False

    try:
        existing = db.query(College).count()
        if existing > 0:
            return existing

        count = 0
        for item in colleges_data:
            insights_data = item.pop("community_insights", None)
            college = College(**item)
            db.add(college)
            db.flush()

            if insights_data:
                insight = CommunityInsight(college_id=college.id, **insights_data)
                db.add(insight)

            count += 1

        db.commit()
        return count
    finally:
        if close_session:
            db.close()


def clear_database(db: Optional[Session] = None):
    if db is None:
        db = SessionLocal()
        close_session = True
    else:
        close_session = False
    try:
        db.query(CommunityInsight).delete()
        db.query(College).delete()
        db.commit()
    finally:
        if close_session:
            db.close()


if __name__ == "__main__":
    count = seed_database()
    print(f"Seeded {count} colleges into the database.")

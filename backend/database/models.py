from typing import Optional
from sqlalchemy import String, Float, Integer, Text, JSON, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.database.base import Base


class College(Base):
    __tablename__ = "colleges"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    location: Mapped[str] = mapped_column(String(255), nullable=False)
    state: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    annual_fees: Mapped[float] = mapped_column(Float, nullable=False, index=True)
    courses_offered: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    streams_accepted: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    exam_cutoffs: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    official_website: Mapped[str] = mapped_column(String(500), nullable=False)
    ranking: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)

    community_insights: Mapped[Optional["CommunityInsight"]] = relationship(
        "CommunityInsight", back_populates="college", uselist=False, cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_college_name_state", "name", "state"),
        Index("idx_college_fees_state", "annual_fees", "state"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "location": self.location,
            "state": self.state,
            "annual_fees": self.annual_fees,
            "courses_offered": self.courses_offered,
            "streams_accepted": self.streams_accepted,
            "exam_cutoffs": self.exam_cutoffs,
            "official_website": self.official_website,
            "ranking": self.ranking,
            "community_insights": self.community_insights.to_dict() if self.community_insights else None,
        }


class CommunityInsight(Base):
    __tablename__ = "community_insights"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    college_id: Mapped[int] = mapped_column(Integer, ForeignKey("colleges.id"), nullable=False, unique=True)
    placements: Mapped[str] = mapped_column(Text, nullable=False, default="")
    hostel_life: Mapped[str] = mapped_column(Text, nullable=False, default="")
    faculty_feedback: Mapped[str] = mapped_column(Text, nullable=False, default="")
    general_reviews: Mapped[str] = mapped_column(Text, nullable=False, default="")
    harsh_truths: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    college: Mapped["College"] = relationship("College", back_populates="community_insights")

    def to_dict(self) -> dict:
        return {
            "placements": self.placements,
            "hostel_life": self.hostel_life,
            "faculty_feedback": self.faculty_feedback,
            "general_reviews": self.general_reviews,
            "harsh_truths": self.harsh_truths,
        }

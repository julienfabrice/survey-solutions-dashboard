from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base


class Interview(Base):
    __tablename__ = "ss_interviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    interview_id = Column(String(64), nullable=False, index=True)
    workspace = Column(String(128), nullable=False)
    questionnaire_id = Column(String(64), nullable=False, index=True)
    status = Column(String(64))
    responsible = Column(String(128))
    update_date = Column(String(64))
    synced_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (UniqueConstraint("interview_id", "workspace", name="uq_interview_workspace"),)

    answers = relationship("InterviewAnswer", back_populates="interview", cascade="all, delete-orphan")


class InterviewAnswer(Base):
    __tablename__ = "ss_interview_answers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    interview_pk = Column(Integer, ForeignKey("ss_interviews.id", ondelete="CASCADE"), nullable=False, index=True)
    variable = Column(String(255), nullable=False)
    roster_suffix = Column(String(64), nullable=True)
    answer = Column(Text)

    interview = relationship("Interview", back_populates="answers")

from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func

from backend.database import Base


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    question_text = Column(Text, nullable=False)
    source = Column(String(100), default="Reddit")
    subreddit = Column(String(100), nullable=True)
    source_url = Column(Text, unique=True, nullable=False)
    group_id = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=True)
    collected_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class ShareOfVoice(Base):
    __tablename__ = "share_of_voice"

    id = Column(Integer, primary_key=True, index=True)
    run_date = Column(String(30), nullable=False)
    model = Column(String(100), nullable=False)
    brand = Column(String(100), nullable=False)
    answers_mentioning = Column(Integer, default=0)
    total_questions = Column(Integer, default=0)


class ContentDraft(Base):
    __tablename__ = "content_drafts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    content_type = Column(String(100), nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
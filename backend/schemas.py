from pydantic import BaseModel, ConfigDict
from typing import Optional


class QuestionSchema(BaseModel):
    id: int
    question_text: str
    source: str
    subreddit: Optional[str] = None
    source_url: str
    group_id: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ShareOfVoiceSchema(BaseModel):
    id: int
    run_date: str
    model: str
    brand: str
    answers_mentioning: int
    total_questions: int

    model_config = ConfigDict(from_attributes=True)


class ContentDraftSchema(BaseModel):
    id: int
    title: str
    content: str
    content_type: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
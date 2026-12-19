
from types import SimpleNamespace

from backend.question_service import (
    normalize_question,
    group_questions,
)


def test_normalize_question():
    result = normalize_question("  Is Hair Fall Normal??  ")

    assert result == "is hair fall normal"


def test_group_duplicate_questions():
    questions = [
        SimpleNamespace(
            question_text="Is hair fall normal?",
            group_id=None,
        ),
        SimpleNamespace(
            question_text="Is hair fall normal!",
            group_id=None,
        ),
    ]

    result = group_questions(questions)

    assert len(result) == 2
    assert result[0].group_id == result[1].group_id

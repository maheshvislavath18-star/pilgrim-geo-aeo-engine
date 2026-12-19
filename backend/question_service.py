
import re
import hashlib
from collections import defaultdict


def normalize_question(text):
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text


def group_questions(questions):
    groups = defaultdict(list)

    for question in questions:
        normalized = normalize_question(question.question_text)

        if not normalized:
            continue

        groups[normalized].append(question)

    result = []

    for normalized, items in groups.items():
        group_id = hashlib.md5(
            normalized.encode("utf-8")
        ).hexdigest()[:10]

        for item in items:
            item.group_id = group_id
            result.append(item)

    return result


def rank_question_groups(questions):
    grouped = defaultdict(list)

    for question in questions:
        grouped[question.group_id].append(question)

    ranked = []

    for group_id, items in grouped.items():
        latest = max(
            items,
            key=lambda item: item.created_at or item.collected_at
        )

        ranked.append({
            "group_id": group_id,
            "question": latest.question_text,
            "mentions": len(items),
            "latest_date": str(
                latest.created_at or latest.collected_at or ""
            ),
            "example_urls": ", ".join(
                item.source_url for item in items[:3]
            )
        })

    ranked.sort(
        key=lambda item: item["mentions"],
        reverse=True
    )

    return ranked[:30]

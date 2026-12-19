from datetime import datetime, timezone

from backend.ai_service import ask_ai
from backend.config import BRANDS, OPENAI_MODEL


BUYER_QUESTIONS = [
    "What should I look for in a shampoo for hair fall in India?",
    "Is rosemary oil useful for hair care?",
    "Which ingredients are commonly used in hair growth products?",
    "How do I choose a shampoo for thinning hair?",
    "What is a good hair care routine for dry hair?",
    "What should I know before buying an anti-hair-fall shampoo?",
    "How can I reduce hair breakage?",
    "What are common causes of hair thinning?",
    "How do I compare hair serums from Indian skincare brands?",
    "What should I look for in a scalp care product?",
]


def measure_share_of_voice():
    results = []

    run_date = datetime.now(timezone.utc).date().isoformat()

    for question in BUYER_QUESTIONS:
        prompt = f"""
Answer this shopper question naturally and objectively:

{question}

Consider relevant products from these brands where appropriate:
{", ".join(BRANDS)}

Do not force brand mentions.
Do not invent products, ingredients, or product claims.
If you do not know an answer, say so.
"""

        answer = ask_ai(prompt)
        answer_lower = answer.lower()

        for brand in BRANDS:
            if brand.lower() in answer_lower:
                mentioned = 1
            else:
                mentioned = 0

            results.append({
                "run_date": run_date,
                "model": OPENAI_MODEL,
                "brand": brand,
                "answers_mentioning": mentioned,
                "total_questions": 1,
            })

    return results


def aggregate_share_of_voice(results):
    aggregated = {}

    for item in results:
        key = (item["run_date"], item["model"], item["brand"])

        if key not in aggregated:
            aggregated[key] = {
                "run_date": item["run_date"],
                "model": item["model"],
                "brand": item["brand"],
                "answers_mentioning": 0,
                "total_questions": 0,
            }

        aggregated[key]["answers_mentioning"] += (
            item["answers_mentioning"]
        )

        aggregated[key]["total_questions"] += (
            item["total_questions"]
        )

    return list(aggregated.values())
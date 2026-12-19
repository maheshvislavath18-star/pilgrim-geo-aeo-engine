from openai import OpenAI

from backend.config import OPENAI_API_KEY, OPENAI_MODEL


def get_openai_client():
    if not OPENAI_API_KEY:
        raise ValueError(
            "OPENAI_API_KEY is missing. "
            "Configure it in your local .env file."
        )

    return OpenAI(api_key=OPENAI_API_KEY)


def ask_ai(prompt):
    client = get_openai_client()

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an ethical beauty and haircare "
                    "content research assistant. "
                    "Use clear, evidence-conscious language. "
                    "Never claim to cure hair loss or guarantee "
                    "hair regrowth. Never invent research, "
                    "statistics, or citations."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.4,
    )

    return response.choices[0].message.content.strip()


def analyse_question(question):
    prompt = f"""
Analyse this customer question:

{question}

Return:
1. Customer intent
2. Main concern
3. Information they are looking for
4. Suggested content topic
5. Recommended content format

Do not make medical claims.
"""

    return ask_ai(prompt)


def generate_content(question, source_urls=None):
    source_urls = source_urls or []

    sources = "\n".join(source_urls)

    prompt = f"""
Create an educational content draft for Pilgrim.

Customer question:
{question}

Research links to review:
{sources}

Create:
- SEO-friendly title
- Short introduction
- Clear sections answering the question
- Frequently asked questions
- Suggested trustworthy sources to verify

Important:
- Do not invent product ingredients or product benefits.
- Do not claim to cure hair fall or guarantee hair growth.
- Do not invent citations or statistics.
- Clearly mark claims requiring human fact-checking.
- Do not pretend the provided links have been verified.

Write in Markdown.
"""

    return ask_ai(prompt)
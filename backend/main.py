import csv
from contextlib import asynccontextmanager
from pathlib import Path
from datetime import datetime, timezone

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from backend.config import BASE_DIR, OPENAI_API_KEY
from backend.database import Base, engine, get_db
from backend.models import Question, ShareOfVoice
from backend.schemas import QuestionSchema, ShareOfVoiceSchema
from backend.reddit_service import collect_reddit_questions
from backend.question_service import (
    group_questions,
    rank_question_groups,
)
from backend.content_service import generate_content_drafts
from backend.share_of_voice import (
    measure_share_of_voice,
    aggregate_share_of_voice,
)
from backend.scheduler import start_scheduler, stop_scheduler


OUTPUT_DIR = BASE_DIR / "output"
CONTENT_DIR = OUTPUT_DIR / "content"

QUESTIONS_CSV = OUTPUT_DIR / "questions.csv"
SOV_CSV = OUTPUT_DIR / "share_of_voice.csv"


def ensure_output_files():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    CONTENT_DIR.mkdir(parents=True, exist_ok=True)

    if not QUESTIONS_CSV.exists():
        with QUESTIONS_CSV.open(
            "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.writer(file)
            writer.writerow([
                "group_id",
                "question",
                "mentions",
                "latest_date",
                "example_urls",
            ])

    if not SOV_CSV.exists():
        with SOV_CSV.open(
            "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.writer(file)
            writer.writerow([
                "run_date",
                "model",
                "brand",
                "answers_mentioning",
                "total_questions",
            ])


def save_questions_csv(question_groups):
    ensure_output_files()

    with QUESTIONS_CSV.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        fieldnames = [
            "group_id",
            "question",
            "mentions",
            "latest_date",
            "example_urls",
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(question_groups)


def append_sov_csv(results):
    ensure_output_files()

    with SOV_CSV.open(
        "a", newline="", encoding="utf-8"
    ) as file:
        fieldnames = [
            "run_date",
            "model",
            "brand",
            "answers_mentioning",
            "total_questions",
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writerows(results)



def run_analysis(db: Session):
    ensure_output_files()

    collection = collect_reddit_questions()
    new_posts = collection["posts"]

    existing_urls = {
        row[0]
        for row in db.query(Question.source_url).all()
    }

    added_count = 0

    for post in new_posts:
        if post["source_url"] in existing_urls:
            continue

        db.add(Question(**post))
        existing_urls.add(post["source_url"])
        added_count += 1

    db.commit()

    all_questions = db.query(Question).all()

    grouped_questions = group_questions(all_questions)

    for question in grouped_questions:
        db.add(question)

    db.commit()

    ranked_questions = rank_question_groups(all_questions)

    save_questions_csv(ranked_questions)

    # Generate the three content drafts
    generated_drafts = 0
    warnings = list(collection["errors"])

    try:
        generated_drafts = generate_content_drafts()
    except Exception as error:
        warnings.append(
            f"Content generation failed: {error}"
        )

    # Measure Share of Voice when an OpenAI key is available
    sov_results = []

    if OPENAI_API_KEY:
        try:
            individual_results = measure_share_of_voice()

            sov_results = aggregate_share_of_voice(
                individual_results
            )

            append_sov_csv(sov_results)

            for item in sov_results:
                db.add(ShareOfVoice(**item))

            db.commit()

        except Exception as error:
            db.rollback()
            warnings.append(
                f"Share of Voice measurement failed: {error}"
            )
    else:
        warnings.append(
            "OpenAI API key missing. AI analysis and "
            "Share of Voice were skipped."
        )

    return {
        "status": "completed",
        "new_questions_collected": len(new_posts),
        "new_questions_saved": added_count,
        "total_questions": len(all_questions),
        "question_groups": len(ranked_questions),
        "content_drafts_created": generated_drafts,
        "share_of_voice_rows": len(sov_results),
        "warnings": warnings,
    }

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_output_files()
    start_scheduler()

    yield

    stop_scheduler()


app = FastAPI(
    title="GEO/AEO Visibility Engine",
    description=(
        "Customer question research, AI visibility "
        "measurement and content opportunity dashboard."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:5175",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
    "http://127.0.0.1:5175",
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "GEO/AEO Visibility Engine API is running",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/run-analysis")
def trigger_analysis(db: Session = Depends(get_db)):
    try:
        return run_analysis(db)
    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


@app.get("/questions", response_model=list[QuestionSchema])
def get_questions(db: Session = Depends(get_db)):
    return (
        db.query(Question)
        .order_by(Question.id.desc())
        .all()
    )


@app.get(
    "/share-of-voice",
    response_model=list[ShareOfVoiceSchema],
)
def get_share_of_voice(db: Session = Depends(get_db)):
    return (
        db.query(ShareOfVoice)
        .order_by(ShareOfVoice.id.desc())
        .all()
    )


@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    total_questions = db.query(Question).count()

    total_groups = (
        db.query(Question.group_id)
        .filter(Question.group_id.isnot(None))
        .distinct()
        .count()
    )

    total_sov_runs = db.query(ShareOfVoice).count()

    return {
        "total_questions": total_questions,
        "total_groups": total_groups,
        "share_of_voice_records": total_sov_runs,
    }


@app.get("/content-drafts")
def get_content_drafts(db: Session = Depends(get_db)):
    drafts = (
        db.query(ContentDraft)
        .order_by(ContentDraft.created_at.desc())
        .limit(3)
        .all()
    )

    return [
        {
            "id": draft.id,
            "title": draft.title,
            "content": draft.content,
            "content_type": draft.content_type,
            "created_at": str(draft.created_at)
        }
        for draft in drafts
    ]
from apscheduler.schedulers.background import BackgroundScheduler

from backend.database import SessionLocal


scheduler = BackgroundScheduler(timezone="UTC")


def weekly_analysis_job():
    from backend.main import run_analysis

    db = SessionLocal()

    try:
        print("Starting scheduled GEO/AEO analysis...")
        result = run_analysis(db)
        print("Scheduled analysis completed:", result)
    except Exception as error:
        print("Scheduled analysis failed:", error)
    finally:
        db.close()


def start_scheduler():
    if not scheduler.running:
        scheduler.add_job(
            weekly_analysis_job,
            trigger="cron",
            day_of_week="mon",
            hour=9,
            minute=0,
            id="weekly_geo_analysis",
            replace_existing=True,
            max_instances=1,
        )

        scheduler.start()


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
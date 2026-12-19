
from datetime import datetime, timezone


def collect_reddit_questions():
    """
    Reddit API is currently unavailable.
    Return an empty result without crashing the application.
    """

    return {
        "posts": [],
        "errors": [
            "Reddit API credentials unavailable. "
            "No Reddit data was collected."
        ],
        "collected_at": datetime.now(timezone.utc).isoformat()
    }

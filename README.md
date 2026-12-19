# Pilgrim GEO/AEO Visibility Engine

A dashboard designed to help understand customer questions, monitor brand mentions in AI-generated answers, and identify content opportunities in the hair-care category.

## Features

- FastAPI backend
- React dashboard with overview and competitive intelligence sections
- Reddit data collection integration
- Question grouping and ranking
- Share of Voice measurement using OpenAI
- Three educational content drafts
- SQLite database
- CSV exports
- Scheduled weekly analysis

## Technology Stack

- Python
- FastAPI
- SQLite
- SQLAlchemy
- React
- Vite
- Pandas
- OpenAI API
- Reddit API
- APScheduler

## Project Structure

- `backend/` – API, database, services and scheduler
- `frontend/` – React dashboard
- `output/questions.csv` – grouped customer questions
- `output/share_of_voice.csv` – brand measurement results
- `output/content/` – three content drafts

## Run Locally

### Backend

```bash
pip install -r requirements.txt
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

API documentation: http://127.0.0.1:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite.

## Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

Configure:
- `OPENAI_API_KEY`
- `REDDIT_CLIENT_ID`
- `REDDIT_CLIENT_SECRET`
- `REDDIT_USER_AGENT`

Never commit your `.env` file or expose API secrets.

## Current Limitations

- Reddit API credentials were not available during the current test, so no Reddit posts were collected.
- OpenAI API credentials were not configured, so AI analysis and Share of Voice measurements were skipped.
- Question grouping currently uses exact normalized text matching rather than semantic clustering.
- Share of Voice currently measures textual brand mentions in configured model answers, not verified citations or visibility across all AI platforms.
- The weekly scheduler runs within the backend process and requires the service to remain active.

## Future Improvements

- Configure and validate Reddit API access.
- Enable OpenAI-powered question analysis and Share of Voice.
- Improve semantic question clustering.
- Add historical trends and verified citation tracking.
- Deploy the application with a persistent database and reliable scheduled jobs.

## Data Integrity

No sample discussions or fabricated Share of Voice results are included. Empty CSV files indicate that the corresponding integrations have not yet collected data.
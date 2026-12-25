# AI Growth Agent

MVP for an AI-powered content-to-conversion workflow: content drafts, video-render queue, multi-platform publishing, lead capture, ad alerts, and AI sales reply suggestions.

## Run locally
Backend:
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Frontend:
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173 and API docs at http://localhost:8000/docs.

## Docker
Copy `.env.example` to `.env`, then run `docker compose up --build`.

## Important
This is a working MVP scaffold with demo providers. Actual video generation, platform publishing, WeCom messaging, and ad reporting require approved official API access and credentials. The demo never sends messages or changes ad budgets. Human approval is required before publishing; sales replies are drafts. Respect consent, opt-outs, platform terms, and applicable privacy laws.

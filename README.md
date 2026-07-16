# BizLens AI

An AI-powered business data analyzer. Upload a CSV/Excel file, ask a question,
and get automated stats, trends, correlations, anomaly detection, plus
AI-generated pros/cons/recommendations (via Groq's free API).

## Project structure

```
business-analyzer/
├── backend/
│   ├── main.py              # FastAPI server
│   ├── analysis_engine.py   # pandas-based cleaning + stats/trends/anomalies
│   ├── ai_insights.py       # sends analysis to Groq, gets business insights
│   └── requirements.txt
├── frontend/
│   ├── login.html
│   ├── home.html
│   ├── styles.css
│   └── script.js
└── render.yaml               # Render deployment config
```

## Run locally

### Backend
```bash
cd backend
pip install -r requirements.txt
export GROQ_API_KEY="your_key_here"   # get a free key at console.groq.com
uvicorn main:app --reload --port 8000
```

### Frontend
Just open `frontend/login.html` in your browser. No build step needed.

## Deploy the backend (Render — free tier)

1. Push this repo to GitHub (see steps below).
2. Go to [render.com](https://render.com) → New → **Blueprint** → connect this repo.
   Render will detect `render.yaml` automatically.
3. When prompted, paste in your `GROQ_API_KEY` as an environment variable.
4. Deploy. Render will give you a live URL like `https://bizlens-ai-backend.onrender.com`.
5. In `frontend/script.js`, update this line to your live URL:
   ```js
   const API_BASE_URL = 'https://bizlens-ai-backend.onrender.com';
   ```

## Deploy the frontend (Vercel — free tier)

1. Go to [vercel.com](https://vercel.com) → New Project → import this repo.
2. Set the root directory to `frontend`.
3. Deploy — Vercel will give you a live link anyone can visit.

## Push this project to GitHub for the first time

```bash
cd business-analyzer
git init
git add .
git commit -m "Initial commit: BizLens AI"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

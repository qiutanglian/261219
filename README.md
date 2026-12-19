# Global News Prototype

A Next.js + FastAPI prototype for cross-language news discovery.

Current standalone Pages demo: `v0.1.0-demo`

## Run locally

### FastAPI

```bash
cd backend
python -m pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Next.js

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

The prototype uses mock news data. Google Translation can be enabled with a
`GOOGLE_TRANSLATION_API_KEY` environment variable for backend translation requests;
without one, the backend returns clearly marked mock translations.
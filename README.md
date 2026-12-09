# First Shift

A mobile-first fresher job feed for 325 fictional listings. The Python package in `jobfeed/` normalizes cities, identifies entry-level roles, removes duplicates, and searches the data newest first.

## Live demo

[https://beeptask-eight.vercel.app/](https://beeptask-eight.vercel.app/)

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app:app --reload --port 8004
```

Open `http://127.0.0.1:8004/` for the page or `http://127.0.0.1:8004/jobs?city=Pune&q=analyst` for filtered JSON. The `city` and `q` parameters are optional; `fresher_only` defaults to `true` and accepts `false` to include all experience levels. CORS is enabled for static frontend hosts.

## Deploy

Deploy the repository root as a Python web service with the start command `uvicorn app:app --host 0.0.0.0 --port $PORT`. For static hosting, deploy `frontend/`; it includes `jobs.json` as a local fallback. Set `API_BASE_URL` at the top of `frontend/app.js` to the backend origin when the API is hosted separately, then redeploy the static files.

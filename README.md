
# AccessAI

AccessAI is a full-stack accessibility evaluation platform for public websites. It combines React, FastAPI, SQLAlchemy, Playwright and axe-core.

## Run locally

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

### Backend

```powershell
cd backend
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m playwright install chromium
uvicorn app.main:app --reload
```

FastAPI documentation: http://127.0.0.1:8000/docs

## Accessibility score

The project score is an indicative metric: `100 - (critical×25 + serious×12 + moderate×6 + minor×2) × affected nodes`, capped at zero. It is not an official WCAG conformance score.

Automated axe-core findings support review and do not replace manual testing.

## Security

The scanner accepts only HTTP/HTTPS URLs, resolves DNS before navigation, rejects private/reserved addresses and limits crawling to five same-origin pages.

# AccessAI


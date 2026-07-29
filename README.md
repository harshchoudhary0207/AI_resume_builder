# AI Resume Builder

An AI-powered Resume Builder built with **CrewAI**, **FastAPI** and **React.js**.
It generates an ATS-friendly resume from a student profile + job description,
scores it like an ATS, gives an improvement plan, and searches for matching
jobs.

## Tech Stack
Python, CrewAI, FastAPI, React.js (Vite)

## Folder Structure
```
ai_resume_builder/
├── main.py              # FastAPI app (all endpoints)
├── agents.py             # CrewAI agents: Resume Writer, ATS Reviewer, Career Coach
├── tasks.py               # CrewAI tasks for each agent
├── crew.py                 # Orchestrates the 3-agent sequential crew
├── job_search.py            # Phase 3: LinkedIn-style job search + match scoring
├── export_utils.py           # Bonus: Markdown -> PDF / DOCX export
├── requirements.txt
├── .env.example
├── inputs/
│   ├── student_profile.txt
│   └── job_description.txt
├── output/                    # resume.md, ats_report.md, improvement_plan.md
└── resume-builder-ui/          # React frontend (Phase 2)
```

## Setup

### 1. Backend
```bash
cd ai_resume_builder
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # then add your OPENAI_API_KEY
uvicorn main:app --reload --port 8000
```

### 2. Frontend
```bash
cd ai_resume_builder/resume-builder-ui
npm install
npm run dev
```
Visit `http://localhost:5173`.

### 3. Quick CLI test (no frontend needed)
```bash
python crew.py
```
This reads `inputs/student_profile.txt` and `inputs/job_description.txt` and
writes `output/resume.md`, `output/ats_report.md`, `output/improvement_plan.md`.

## API Endpoints
| Method | Endpoint            | Description                                   |
|--------|---------------------|------------------------------------------------|
| POST   | `/generate-resume`  | Runs the 3-agent crew, returns resume/ATS/plan |
| GET    | `/search-jobs`      | Ranked, filterable job search (Phase 3)        |
| POST   | `/export`           | Export resume Markdown to PDF or DOCX          |
| GET    | `/download/{name}`  | Download a generated file from `output/`       |
| GET    | `/health`           | Health check                                   |

## Notes on Phase 3 (Job Search)
Real LinkedIn scraping violates their Terms of Service, so `job_search.py`
is written against a generic RapidAPI-style LinkedIn-jobs-search endpoint
(`LinkedInJobSearchClient`). If `LINKEDIN_API_KEY` is not set in `.env`,
the app automatically falls back to `MockJobSearchClient`, which returns
realistic sample data so the full Phase 1-3 flow is demoable and gradable
without any paid API key.

## Bonus Features Implemented
- [x] Export Resume to PDF / DOCX (`export_utils.py`, `/export` endpoint)
- [x] Dark Mode (frontend, `DarkModeToggle.jsx`)
- [ ] Cover Letter Generator - not implemented (documented as a future extension)
- [ ] LinkedIn About Section Generator - not implemented
- [ ] Interview Question Generator - not implemented
- [ ] Authentication - not implemented
- [ ] Drag & Drop Upload - not implemented (standard file input used instead)
- [ ] Skills Gap Dashboard - not implemented (Improvement Plan view covers this partially)

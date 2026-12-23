# 📄 AI Resume Analyzer

Upload a resume, paste a job description, and get an ATS-style match score, the skills you're missing, and concrete suggestions to improve your resume.

> 🚧 Work in progress: being built in public, one milestone at a time.

## Planned architecture
```
Next.js frontend  ──►  FastAPI backend
                         ├─ parsing   (PDF / DOCX / TXT → text)
                         ├─ skills    (taxonomy-based skill extraction)
                         ├─ scoring   (TF-IDF similarity + skill coverage + section checks)
                         └─ advisor   (LLM suggestions, rule-based fallback)
```

## Roadmap
- [x] FastAPI backend skeleton
- [x] Resume parsing (PDF, DOCX, TXT)
- [x] Skill extraction
- [x] Match scoring engine
- [x] Next.js frontend
- [x] Results dashboard
- [x] LLM-powered suggestions
- [ ] Docker setup
- [ ] CI pipeline

## Run the backend
```bash
cd backend
python -m venv .venv && .venv\Scripts\activate   # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://localhost:8000/docs for the interactive API docs.

## Run the frontend
```bash
cd frontend
cp .env.example .env.local      # points the UI at the API
npm install
npm run dev                     # http://localhost:3000
```

# Fintech Assessment API (FastAPI + Supabase)

## Setup
1. Python 3.10+
2. Create and fill `.env` with `SUPABASE_URL` and `SUPABASE_KEY`.
3. Install deps:
```bash
pip install -r requirements.txt
```
4. Run migrations (execute SQL in your Supabase project):
   - Apply `app/db/migrations.sql` in the SQL editor.
5. Run API:
```bash
uvicorn app.main:app --reload
```

## Auth (demo)
- Send headers: `X-Role: Recruiter|Admin|Candidate`, `X-User-Id: <int>`

## Endpoints (prefix `/api`)
- POST `/assessments/packs` (Recruiter/Admin)
- POST `/assessments/questions` (Recruiter/Admin)
- GET `/assessments/packs/{pack_id}`
- POST `/assessments/applications/{application_id}/start/{pack_id}` (Candidate)
- POST `/assessments/attempts/{attempt_id}/answer` (Candidate)
- POST `/assessments/attempts/{attempt_id}/complete` (Candidate)
- GET `/health`

## Notes
- Answers stored in `assessment_answer`; attempt lifecycle in `assessment_attempt`.
- On completion, application status set to `Assessed` if score >= pack `passing_score`, else `Outcome`.
- An `assessment_result` row is inserted/updated for reporting compatibility.

## Sample SQL
Use your Supabase SQL editor to insert a pack and questions, or build an admin UI. 
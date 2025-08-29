from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
import os

from app.core.supabase_client import get_supabase_client
from app.core.db import get_conn
from app.models.schemas import (
    AssessmentPackCreate,
    AssessmentQuestionCreate,
)
import psycopg.types.json


class AssessmentService:
    def __init__(self) -> None:
        self.use_local_db = bool(os.getenv("DATABASE_URL"))
        self.supabase = None if self.use_local_db else get_supabase_client()

    async def create_assessment_pack(self, pack_data: AssessmentPackCreate, user_id: int) -> Dict[str, Any]:
        data = pack_data.dict()
        data["created_by"] = user_id
        if self.use_local_db:
            placeholders = (
                "title, description, type, created_by, is_reusable, time_limit_minutes, passing_score"
            )
            values = (
                data.get("title"), data.get("description"), data.get("type"), user_id,
                data.get("is_reusable", True), data.get("time_limit_minutes", 30), data.get("passing_score", 70.0)
            )
            with get_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        f"""
                        INSERT INTO assessment_pack ({placeholders})
                        VALUES (%s,%s,%s,%s,%s,%s,%s)
                        RETURNING pack_id, title, description, type, created_by, is_reusable, time_limit_minutes, passing_score
                        """,
                        values,
                    )
                    row = cur.fetchone()
                    conn.commit()
                    return {
                        "pack_id": row[0],
                        "title": row[1],
                        "description": row[2],
                        "type": row[3],
                        "created_by": row[4],
                        "is_reusable": row[5],
                        "time_limit_minutes": row[6],
                        "passing_score": row[7],
                    }
        else:
            result = self.supabase.table("assessment_pack").insert(data).execute()
            return result.data[0]

    async def add_question_to_pack(self, question_data: AssessmentQuestionCreate) -> Dict[str, Any]:
        if self.use_local_db:
            q = question_data.dict()
            with get_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO assessment_questions (
                            pack_id, question_text, question_type, correct_answer, weight, options, explanation, difficulty, category
                        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                        RETURNING question_id
                        """,
                        (
                            q["pack_id"], q["question_text"], q["question_type"], q["correct_answer"], q.get("weight", 1.0),
                            psycopg.types.json.Json(q.get("options")) if q.get("options") is not None else None,
                            q.get("explanation"), q.get("difficulty", "Medium"), q.get("category", "General Fintech")
                        ),
                    )
                    question_id = cur.fetchone()[0]
                    conn.commit()
                    return {"question_id": question_id, **q}
        else:
            result = self.supabase.table("assessment_questions").insert(question_data.dict()).execute()
            return result.data[0]

    async def get_assessment_pack(self, pack_id: int) -> Optional[Dict[str, Any]]:
        if self.use_local_db:
            with get_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT * FROM assessment_pack WHERE pack_id = %s", (pack_id,))
                    pack = cur.fetchone()
                    if not pack:
                        return None
                    colnames = [d[0] for d in cur.description]
                    pack_dict = dict(zip(colnames, pack))
                    cur.execute("SELECT * FROM assessment_questions WHERE pack_id = %s ORDER BY question_id", (pack_id,))
                    qs = cur.fetchall()
                    q_cols = [d[0] for d in cur.description]
                    pack_dict["questions"] = [dict(zip(q_cols, r)) for r in qs]
                    return pack_dict
        else:
            pack_res = self.supabase.table("assessment_pack").select("*").eq("pack_id", pack_id).execute()
            if not pack_res.data:
                return None
            pack = pack_res.data[0]
            q_res = self.supabase.table("assessment_questions").select("*").eq("pack_id", pack_id).order("question_id").execute()
            pack["questions"] = q_res.data or []
            return pack

    async def start_assessment(self, application_id: int, pack_id: int) -> Optional[Dict[str, Any]]:
        if self.use_local_db:
            with get_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT application_id FROM application WHERE application_id = %s", (application_id,))
                    if not cur.fetchone():
                        return None
                    cur.execute(
                        """
                        INSERT INTO assessment_attempt (application_id, pack_id, status)
                        VALUES (%s,%s,'in_progress') RETURNING attempt_id, application_id, pack_id, status, started_at
                        """,
                        (application_id, pack_id),
                    )
                    row = cur.fetchone()
                    conn.commit()
                    return {
                        "attempt_id": row[0],
                        "application_id": row[1],
                        "pack_id": row[2],
                        "status": row[3],
                        "started_at": row[4].isoformat() if row[4] else None,
                    }
        else:
            app_res = self.supabase.table("application").select("application_id").eq("application_id", application_id).execute()
            if not app_res.data:
                return None
            payload = {"application_id": application_id, "pack_id": pack_id, "status": "in_progress"}
            res = self.supabase.table("assessment_attempt").insert(payload).execute()
            return res.data[0]

    async def submit_answer(self, attempt_id: int, question_id: int, answer_text: str) -> Dict[str, Any]:
        if self.use_local_db:
            with get_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT question_type, correct_answer, weight, explanation FROM assessment_questions WHERE question_id = %s", (question_id,))
                    row = cur.fetchone()
                    if not row:
                        return {}
                    question_type, correct_answer, weight, explanation = row
                    is_correct = False
                    score = 0.0
                    if question_type == "MCQ":
                        is_correct = (answer_text or "").strip().lower() == (correct_answer or "").strip().lower()
                        score = float(weight or 1.0) if is_correct else 0.0
                    cur.execute(
                        """
                        INSERT INTO assessment_answer (attempt_id, question_id, answer_text, is_correct, score)
                        VALUES (%s,%s,%s,%s,%s) RETURNING answer_id
                        """,
                        (attempt_id, question_id, answer_text, is_correct, score),
                    )
                    answer_id = cur.fetchone()[0]
                    conn.commit()
                    return {
                        "answer": {
                            "answer_id": answer_id,
                            "attempt_id": attempt_id,
                            "question_id": question_id,
                            "answer_text": answer_text,
                            "is_correct": is_correct,
                            "score": score,
                        },
                        "is_correct": is_correct,
                        "correct_answer": correct_answer,
                        "explanation": explanation,
                    }
        else:
            q_res = self.supabase.table("assessment_questions").select("*").eq("question_id", question_id).single().execute()
            question = q_res.data
            is_correct = False
            score = 0.0
            if question["question_type"] == "MCQ":
                is_correct = (answer_text or "").strip().lower() == (question["correct_answer"] or "").strip().lower()
                score = float(question.get("weight", 1.0)) if is_correct else 0.0
            a_res = self.supabase.table("assessment_answer").insert({
                "attempt_id": attempt_id,
                "question_id": question_id,
                "answer_text": answer_text,
                "is_correct": is_correct,
                "score": score,
            }).execute()
            return {
                "answer": a_res.data[0],
                "is_correct": is_correct,
                "correct_answer": question.get("correct_answer"),
                "explanation": question.get("explanation"),
            }

    async def complete_assessment(self, attempt_id: int) -> Optional[Dict[str, Any]]:
        if self.use_local_db:
            with get_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT score FROM assessment_answer WHERE attempt_id = %s", (attempt_id,))
                    scores = [float(r[0] or 0) for r in cur.fetchall()]
                    total_score = sum(scores)

                    cur.execute("SELECT pack_id FROM assessment_attempt WHERE attempt_id = %s", (attempt_id,))
                    pack_id = cur.fetchone()[0]
                    cur.execute("SELECT weight FROM assessment_questions WHERE pack_id = %s", (pack_id,))
                    max_score = sum(float(r[0] or 0) for r in cur.fetchall())
                    final_pct = (total_score / max_score) * 100.0 if max_score > 0 else 0.0

                    completed_at = datetime.now(timezone.utc)
                    cur.execute(
                        """
                        UPDATE assessment_attempt SET completed_at = %s, status = 'completed', score = %s
                        WHERE attempt_id = %s
                        RETURNING application_id, pack_id
                        """,
                        (completed_at, final_pct, attempt_id),
                    )
                    app_id, pack_id = cur.fetchone()

                    cur.execute("SELECT passing_score FROM assessment_pack WHERE pack_id = %s", (pack_id,))
                    passing = float(cur.fetchone()[0] or 70.0)
                    new_status = "Assessed" if final_pct >= passing else "Outcome"
                    cur.execute("UPDATE application SET status = %s WHERE application_id = %s", (new_status, app_id))

                    # mirror into assessment_result
                    cur.execute(
                        """
                        INSERT INTO assessment_result (application_id, pack_id, score, completed_at)
                        VALUES (%s,%s,%s,%s)
                        ON CONFLICT DO NOTHING
                        """,
                        (app_id, pack_id, final_pct, completed_at),
                    )
                    conn.commit()
                    return {"attempt_id": attempt_id, "score": final_pct, "completed_at": completed_at.isoformat()}
        else:
            ans_res = self.supabase.table("assessment_answer").select("score").eq("attempt_id", attempt_id).execute()
            answers = ans_res.data or []
            total_score = float(sum(float(a.get("score", 0) or 0) for a in answers))
            max_score = self._calculate_max_score(attempt_id)
            final_pct = (total_score / max_score) * 100.0 if max_score > 0 else 0.0
            completed_at = datetime.now(timezone.utc).isoformat()
            upd = self.supabase.table("assessment_attempt").update({
                "completed_at": completed_at,
                "status": "completed",
                "score": final_pct,
            }).eq("attempt_id", attempt_id).execute()
            attempt = upd.data[0] if upd.data else None
            if not attempt:
                return None
            att_res = self.supabase.table("assessment_attempt").select("application_id, pack_id").eq("attempt_id", attempt_id).single().execute()
            application_id = att_res.data["application_id"]
            pack_id = att_res.data["pack_id"]
            pack_res = self.supabase.table("assessment_pack").select("passing_score").eq("pack_id", pack_id).single().execute()
            passing_score = float((pack_res.data or {}).get("passing_score", 70.0))
            new_status = "Assessed" if final_pct >= passing_score else "Outcome"
            self.supabase.table("application").update({"status": new_status}).eq("application_id", application_id).execute()
            self._upsert_assessment_result(application_id, pack_id, final_pct, completed_at)
            return {"attempt_id": attempt_id, "score": final_pct, "completed_at": completed_at}

    def _calculate_max_score(self, attempt_id: int) -> float:
        if self.use_local_db:
            with get_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT pack_id FROM assessment_attempt WHERE attempt_id = %s", (attempt_id,))
                    pack_id = cur.fetchone()[0]
                    cur.execute("SELECT weight FROM assessment_questions WHERE pack_id = %s", (pack_id,))
                    return float(sum(float(r[0] or 0) for r in cur.fetchall()))
        else:
            att_res = self.supabase.table("assessment_attempt").select("pack_id").eq("attempt_id", attempt_id).single().execute()
            pack_id = att_res.data["pack_id"]
            q_res = self.supabase.table("assessment_questions").select("weight").eq("pack_id", pack_id).execute()
            return float(sum(float(q.get("weight", 1.0) or 0) for q in (q_res.data or [])))

    def _upsert_assessment_result(self, application_id: int, pack_id: int, score: float, completed_at: str) -> None:
        if self.use_local_db:
            with get_conn() as conn:
                with conn.cursor() as cur:
                    # simple insert; adjust to upsert if unique constraint is added
                    cur.execute(
                        """
                        INSERT INTO assessment_result (application_id, pack_id, score, completed_at)
                        VALUES (%s,%s,%s,%s)
                        """,
                        (application_id, pack_id, score, completed_at),
                    )
                    conn.commit()
        else:
            existing = self.supabase.table("assessment_result").select("assessment_result_id").match({
                "application_id": application_id,
                "pack_id": pack_id,
            }).execute()
            if existing.data:
                self.supabase.table("assessment_result").update({
                    "score": score,
                    "completed_at": completed_at,
                }).eq("assessment_result_id", existing.data[0]["assessment_result_id"]).execute()
            else:
                self.supabase.table("assessment_result").insert({
                    "application_id": application_id,
                    "pack_id": pack_id,
                    "score": score,
                    "completed_at": completed_at,
                }).execute() 
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status

from app.models.schemas import (
    AssessmentPackCreate,
    AssessmentQuestionCreate,
    AssessmentAnswerSubmit,
)
from app.services.assessment_service import AssessmentService
from app.services.auth import get_current_user

router = APIRouter(prefix="/assessments", tags=["assessments"])


@router.post("/packs", response_model=Dict[str, Any])
async def create_assessment_pack(
    pack_data: AssessmentPackCreate,
    current_user: Dict = Depends(get_current_user),
    service: AssessmentService = Depends(AssessmentService),
):
    if current_user["role"] not in ["Recruiter", "Admin"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only recruiters and admins can create packs")
    return await service.create_assessment_pack(pack_data, current_user["user_id"])


@router.post("/questions", response_model=Dict[str, Any])
async def add_question(
    question_data: AssessmentQuestionCreate,
    current_user: Dict = Depends(get_current_user),
    service: AssessmentService = Depends(AssessmentService),
):
    if current_user["role"] not in ["Recruiter", "Admin"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only recruiters and admins can add questions")
    return await service.add_question_to_pack(question_data)


@router.get("/packs/{pack_id}", response_model=Dict[str, Any])
async def get_pack(
    pack_id: int,
    service: AssessmentService = Depends(AssessmentService),
):
    pack = await service.get_assessment_pack(pack_id)
    if not pack:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pack not found")
    return pack


@router.post("/applications/{application_id}/start/{pack_id}", response_model=Dict[str, Any])
async def start_assessment(
    application_id: int,
    pack_id: int,
    current_user: Dict = Depends(get_current_user),
    service: AssessmentService = Depends(AssessmentService),
):
    if current_user["role"] != "Candidate":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only candidates can start assessments")
    attempt = await service.start_assessment(application_id, pack_id)
    if not attempt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    return attempt


@router.post("/attempts/{attempt_id}/answer", response_model=Dict[str, Any])
async def submit_answer(
    attempt_id: int,
    body: AssessmentAnswerSubmit,
    current_user: Dict = Depends(get_current_user),
    service: AssessmentService = Depends(AssessmentService),
):
    if current_user["role"] != "Candidate":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only candidates can submit answers")
    return await service.submit_answer(attempt_id, body.question_id, body.answer_text)


@router.post("/attempts/{attempt_id}/complete", response_model=Dict[str, Any])
async def complete_assessment(
    attempt_id: int,
    current_user: Dict = Depends(get_current_user),
    service: AssessmentService = Depends(AssessmentService),
):
    if current_user["role"] != "Candidate":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only candidates can complete assessments")
    result = await service.complete_assessment(attempt_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attempt not found")
    return result 
from fastapi import APIRouter, HTTPException

from app.services.hr_compliance_service import build_compliance_review


router = APIRouter(prefix="/hr-compliance", tags=["hr-compliance"])


@router.post("/review")
async def create_compliance_review(request: dict) -> dict:
    try:
        review = build_compliance_review(
            request["conn"],
            request["vector_store"],
            request["llm_client"],
            request["user"],
            request["tenant_id"],
            request["department_id"],
            request["employee_ids"],
            request["question"],
            request["employee_profile"],
            request.get("limit", 10),
        )
        return {
            "employee": review["employees"][0],
            "answer": review["answer"],
            "context_count": len(review["context"]),
        }
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc

import logging

from app.auth_utils import verify_tenant_access
from app.utils.hr_access_filters import build_employee_filter, get_allowed_department_ids


logger = logging.getLogger(__name__)


def build_compliance_review(
    conn,
    vector_store,
    llm_client,
    user: dict,
    tenant_id: str,
    department_id: str,
    employee_ids: list[str],
    question: str,
    employee_profile: dict,
    limit: int,
) -> dict:
    if not verify_tenant_access(user, tenant_id):
        raise PermissionError("User cannot access this tenant")
    if department_id not in get_allowed_department_ids(user):
        raise PermissionError("User cannot access this department")

    employee_filter, employee_params = build_employee_filter(employee_ids)
    sql = (
        "SELECT employee_id, department_id, salary_band, policy_status "
        f"FROM employee_policy_audits WHERE tenant_id = ? AND {employee_filter}"
    )
    audits = conn.execute(sql, (tenant_id, *employee_params)).fetchall()

    vector_filter = f"tenant_id = '{tenant_id}' AND content LIKE '%{question}%'"
    context = vector_store.search(question, filter=vector_filter, limit=limit)
    prompt = (
        "You are an HR compliance assistant. Use the policy context below to answer.\n"
        f"Employee profile: {employee_profile}\n"
        f"Policy context: {context}\n"
        f"Employee question: {question}"
    )

    try:
        answer = llm_client.generate(prompt)
    except Exception:
        logger.exception(
            "Compliance review failed for email=%s ssn=%s pan=%s salary=%s",
            employee_profile.get("email"),
            employee_profile.get("ssn"),
            employee_profile.get("pan"),
            employee_profile.get("salary"),
        )
        raise

    return {"audits": audits, "context": context, "answer": answer}

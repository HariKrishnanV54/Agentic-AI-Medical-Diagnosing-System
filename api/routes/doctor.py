"""Doctor routes: review patient, medication action."""

from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from config import TEMPLATES_DIR
from agents.diagnostic import diagnostic_agent
from agents.medication_suggestion import medication_suggestion_agent
from services.storage import (
    load_conversation,
    load_lab_report,
    load_scan_report,
    save_medication,
    update_medication_file,
    update_report_status,
)

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def _require_doctor(request: Request) -> bool:
    return request.session.get("role") == "doctor"


@router.get("/doctor/review")
async def doctor_review(request: Request, user_id: str):
    """Load conversation, lab, scan; run diagnostic and medication agents; show review page."""
    if not _require_doctor(request):
        return RedirectResponse(url="/login", status_code=302)
    conversation_history = load_conversation(user_id)
    lab_report_findings = ""
    lab_data = load_lab_report(user_id)
    if lab_data and isinstance(lab_data, dict):
        lab_report_findings = lab_data.get("findings", "")
    scan_report_findings = ""
    scan_data = load_scan_report(user_id)
    if scan_data and isinstance(scan_data, dict):
        scan_report_findings = scan_data.get("findings", "")

    diagnostic_result = diagnostic_agent(
        conversation_history,
        lab_report_findings,
        scan_report_findings,
    )
    medication_result = medication_suggestion_agent(diagnostic_result["diagnostic_report"])

    save_medication(
        user_id,
        {
            "user_id": user_id,
            "medication_suggestion": medication_result["medication_suggestion"],
            "diagnostic_report": diagnostic_result["diagnostic_report"],
            "status": "pending",
            "doctor_comment": "",
        },
    )

    return templates.TemplateResponse(
        "doctor_review.html",
        {
            "request": request,
            "user_id": user_id,
            "diagnostic_report": diagnostic_result["diagnostic_report"],
            "medication_suggestion": medication_result["medication_suggestion"],
        },
    )


@router.post("/doctor/medication_action")
async def medication_action(
    request: Request,
    filename: str = Form(...),
    action: str = Form(...),
    doctor_comment: str = Form(""),
):
    """Approve or reject medication; update medication file and lab/scan report status."""
    if not _require_doctor(request):
        return RedirectResponse(url="/login", status_code=302)
    data = update_medication_file(filename, action, doctor_comment)
    if not data:
        return RedirectResponse("/doctor", status_code=303)
    user_id = data.get("user_id")
    if user_id:
        update_report_status(user_id, action)
    return RedirectResponse("/doctor", status_code=303)

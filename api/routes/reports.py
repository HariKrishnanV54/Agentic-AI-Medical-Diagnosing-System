"""Report routes: analyze lab report and scan result (image upload)."""

from fastapi import APIRouter, File, UploadFile, Request
from fastapi.responses import JSONResponse

from agents.vision import extract_image_content_with_openai
from agents.lab_report_analyzer import lab_report_analyzer_agent
from agents.scan_result_analyzer import scan_result_analyzer_agent
from services.storage import save_lab_report, save_scan_report

router = APIRouter()

ALLOWED_IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tiff")
DEFAULT_USER_ID = "user1"


def _user_id_from_session(request: Request) -> str | None:
    """Return user_id if logged in as user, else None."""
    if request.session.get("role") == "user" and request.session.get("user_id"):
        return request.session["user_id"]
    return None


def _is_image(filename: str) -> bool:
    return filename.lower().endswith(ALLOWED_IMAGE_EXTENSIONS)


@router.post("/analyze_lab_report")
async def analyze_lab_report(request: Request, file: UploadFile = File(...)):
    """Upload lab report image; extract text, analyze, save for doctor review."""
    user_id = _user_id_from_session(request)
    if not user_id:
        return JSONResponse(
            {"detail": "Please log in as a patient to upload lab reports."},
            status_code=401,
        )
    if not _is_image(file.filename or ""):
        return JSONResponse(
            {"detail": "Only image files are supported for analysis at this time."},
            status_code=400,
        )
    image_bytes = await file.read()
    try:
        extracted_text = await extract_image_content_with_openai(image_bytes, file.filename or "")
    except Exception:
        return JSONResponse(
            {"detail": "Could not read the image file. Please upload a valid image file."},
            status_code=400,
        )
    lab_result = lab_report_analyzer_agent(extracted_text)
    save_lab_report(
        user_id,
        {
            "user_id": user_id,
            "filename": file.filename,
            "findings": lab_result["findings"],
            "type": "lab",
            "status": "pending",
        },
    )
    return JSONResponse({"detail": "Lab report processed and saved for doctor review."})


@router.post("/analyze_scan_result")
async def analyze_scan_result(request: Request, file: UploadFile = File(...)):
    """Upload scan result image; extract text, analyze, save for doctor review."""
    user_id = _user_id_from_session(request)
    if not user_id:
        return JSONResponse(
            {"detail": "Please log in as a patient to upload scan results."},
            status_code=401,
        )
    if not _is_image(file.filename or ""):
        return JSONResponse(
            {"detail": "Only image files are supported for analysis at this time."},
            status_code=400,
        )
    image_bytes = await file.read()
    try:
        extracted_text = await extract_image_content_with_openai(image_bytes, file.filename or "")
    except Exception as e:
        return JSONResponse(
            {"detail": f"Could not extract content from image: {e}"},
            status_code=400,
        )
    scan_result = scan_result_analyzer_agent(extracted_text)
    save_scan_report(
        user_id,
        {
            "user_id": user_id,
            "filename": file.filename,
            "findings": scan_result["findings"],
            "type": "scan",
            "status": "pending",
        },
    )
    return JSONResponse({"detail": "Scan result processed and saved for doctor review."})

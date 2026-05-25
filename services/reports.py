"""Aggregate pending lab/scan reports by user."""

from services.storage import list_report_files, read_json


def get_pending_requests_by_user():
    """Return list of dicts: {user_id, lab, scan} for users with pending reports."""
    user_reports = {}
    for p in list_report_files():
        data = read_json(p)
        if not isinstance(data, dict) or data.get("status") != "pending":
            continue
        user_id = data.get("user_id")
        if user_id not in user_reports:
            user_reports[user_id] = {"user_id": user_id, "lab": None, "scan": None}
        if data.get("type") == "lab":
            user_reports[user_id]["lab"] = data
        elif data.get("type") == "scan":
            user_reports[user_id]["scan"] = data
    return list(user_reports.values())

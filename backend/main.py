import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from gmail_service import (
    get_service, get_profile, build_report,
    preview_trash, permanently_delete_trash,
    preview_read_inbox, move_read_inbox_to_trash,
    send_test_email
)

app = FastAPI(title="MailSentinel API", version="1.0.0")

# Restrict the backend to Chrome extension origins.
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"chrome-extension://[a-p]{32}",
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class ConfirmRequest(BaseModel):
    confirmation: str

@app.get("/api/status")
def status():
    try:
        return {"connected": True, "profile": get_profile(get_service())}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/api/report")
def report():
    try:
        return build_report(get_service())
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/api/trash/preview")
def trash_preview():
    try:
        return preview_trash(get_service(), limit=3)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.post("/api/trash/delete")
def trash_delete(body: ConfirmRequest):
    if body.confirmation != "DELETE":
        raise HTTPException(status_code=400, detail="Type DELETE to confirm.")
    try:
        return permanently_delete_trash(get_service(), limit=3)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/api/read/preview")
def read_preview():
    try:
        return preview_read_inbox(get_service())
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.post("/api/read/trash")
def read_trash(body: ConfirmRequest):
    if body.confirmation != "MOVE":
        raise HTTPException(status_code=400, detail="Type MOVE to confirm.")
    try:
        return move_read_inbox_to_trash(get_service(), limit=100)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.post("/api/send-test")
def send_test():
    try:
        return send_test_email(get_service())
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

import os
from pathlib import Path
from email.mime.text import MIMEText
import base64

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

BASE_DIR = Path(__file__).resolve().parent
CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"

SCOPES = [
    "https://mail.google.com/",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.send",
]
TEST_RECIPIENT = os.getenv("MAILSENTINEL_TEST_RECIPIENT", "")

def get_service():
    creds = None

    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())

    if not creds or not creds.valid:
        if not CREDENTIALS_FILE.exists():
            raise FileNotFoundError(
                "credentials.json not found. Put your Google OAuth Desktop client JSON in backend/."
            )
        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_FILE), SCOPES
        )
        creds = flow.run_local_server(port=0)

    TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    return build("gmail", "v1", credentials=creds, cache_discovery=False)

def get_profile(service):
    profile = service.users().getProfile(userId="me").execute()
    return {
        "email": profile.get("emailAddress", ""),
        "messages_total": profile.get("messagesTotal", 0),
        "threads_total": profile.get("threadsTotal", 0),
    }

def count_query(service, query):
    total = 0
    page_token = None
    while True:
        result = service.users().messages().list(
            userId="me",
            q=query,
            includeSpamTrash=True,
            maxResults=500,
            pageToken=page_token,
        ).execute()
        total += len(result.get("messages", []))
        page_token = result.get("nextPageToken")
        if not page_token:
            return total

def build_report(service):
    spam = count_query(service, "in:spam")
    not_spam = count_query(service, "in:anywhere -in:spam")
    profile = get_profile(service)
    return {
        "email": profile["email"],
        "spam": spam,
        "not_spam": not_spam,
        "total": spam + not_spam,
    }

def list_messages(service, query=None, label_ids=None, limit=10):
    kwargs = {"userId": "me", "maxResults": min(limit, 500)}
    if query:
        kwargs["q"] = query
    if label_ids:
        kwargs["labelIds"] = label_ids
    result = service.users().messages().list(**kwargs).execute()
    return result.get("messages", [])

def message_summary(service, message_id):
    msg = service.users().messages().get(
        userId="me", id=message_id, format="metadata",
        metadataHeaders=["Subject", "From"]
    ).execute()
    headers = {
        h["name"].lower(): h["value"]
        for h in msg.get("payload", {}).get("headers", [])
    }
    return {
        "id": message_id,
        "subject": headers.get("subject", "(No subject)"),
        "from": headers.get("from", "(Unknown sender)"),
        "snippet": msg.get("snippet", ""),
    }

def preview_trash(service, limit=10):
    messages = list_messages(service, label_ids=["TRASH"], limit=limit)
    return {
        "selected": [message_summary(service, m["id"]) for m in messages],
        "limit": limit,
        "note": "Preview only. Nothing has been deleted.",
    }

def permanently_delete_trash(service, limit=10):
    messages = list_messages(service, label_ids=["TRASH"], limit=limit)
    deleted = 0
    for message in messages:
        service.users().messages().delete(
            userId="me", id=message["id"]
        ).execute()
        deleted += 1
    return {"deleted": deleted, "message": f"Permanently deleted {deleted} message(s)."}

def preview_read_inbox(service):
    count = count_query(service, "in:inbox is:read")
    return {
        "count": count,
        "maximum_per_action": 100,
        "note": "Preview only. Nothing has been moved.",
    }

def move_read_inbox_to_trash(service, limit=100):
    messages = list_messages(service, query="in:inbox is:read", limit=limit)
    moved = 0
    for message in messages:
        service.users().messages().trash(
            userId="me", id=message["id"]
        ).execute()
        moved += 1
    return {
        "moved": moved,
        "limit": limit,
        "message": f"Moved {moved} read Inbox message(s) to Trash. Maximum 100 per action.",
    }

def send_test_email(service):
    if not TEST_RECIPIENT:
        raise ValueError(
            "Set MAILSENTINEL_TEST_RECIPIENT to an email address before using Send test email."
        )
    message = MIMEText("Hello! This is a test message from MailSentinel.")
    message["to"] = TEST_RECIPIENT
    message["subject"] = "MailSentinel Test Mail"
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service.users().messages().send(
        userId="me", body={"raw": raw}
    ).execute()
    return {"sent": True, "recipient": TEST_RECIPIENT}

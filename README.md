# MailSentinel Chrome Extension

## Requirements
- Python 3.10+
- Google Cloud project with Gmail API enabled
- OAuth client type: Desktop app
- Gmail account added as an OAuth test user

## 1. Backend setup
Copy your downloaded OAuth Desktop client JSON to:
`backend/credentials.json`

Open a terminal in `backend/`:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Set the test recipient (PowerShell):
```powershell
$env:MAILSENTINEL_TEST_RECIPIENT="your-email@gmail.com"
```

Start the backend:
```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

On first run, Google OAuth opens in your browser. Sign in and approve the requested Gmail permissions. The backend saves `backend/token.json`.

Keep `credentials.json` and `token.json` private. Never put them in the extension folder or commit them to Git.

## 2. Load extension in Chrome
1. Open `chrome://extensions`
2. Enable Developer mode.
3. Click Load unpacked.
4. Select the `extension/` folder.
5. Pin MailSentinel from the Chrome Extensions menu.

## 3. Use
Keep the backend terminal running. Open Gmail and click the MailSentinel toolbar icon.
- Refresh report: reads Gmail label counts.
- Preview read Inbox: shows count; type MOVE to move at most 100 read Inbox messages to Trash.
- Preview Trash cleanup: shows up to 3 selected messages; type DELETE to permanently delete them.
- Send test email: sends to `MAILSENTINEL_TEST_RECIPIENT`.

## Security notes
- The backend binds to 127.0.0.1, not all network interfaces.
- The extension talks only to the local backend.
- OAuth credentials and tokens stay in the backend.
- Permanent deletion is irreversible. Inspect the preview before confirming.
- The extension popup is a toolbar popup; it can be opened while Gmail is active, but it does not inject controls into Gmail's page.

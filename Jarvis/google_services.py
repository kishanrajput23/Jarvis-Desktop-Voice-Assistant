"""Read-only Google Calendar and Gmail access."""

from __future__ import annotations

import datetime
import os
from pathlib import Path

CALENDAR_SCOPE = "https://www.googleapis.com/auth/calendar.events.readonly"
GMAIL_SCOPE = "https://www.googleapis.com/auth/gmail.readonly"


class GoogleIntegrationError(RuntimeError):
    """Raised when Google read-only access is unavailable."""


def _service(data_directory: Path, api: str, version: str, scope: str):
    client_secrets = os.environ.get("JARVIS_GOOGLE_CLIENT_SECRETS")
    if not client_secrets:
        raise GoogleIntegrationError("Set JARVIS_GOOGLE_CLIENT_SECRETS to your desktop OAuth client file.")
    client_path = Path(client_secrets).expanduser()
    if not client_path.is_file():
        raise GoogleIntegrationError("The configured Google OAuth client file does not exist.")

    try:
        from google.auth.exceptions import GoogleAuthError
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from googleapiclient.errors import HttpError
        from oauthlib.oauth2.rfc6749.errors import OAuth2Error
    except ImportError as exc:
        raise GoogleIntegrationError('Install Google support with `pip install ".[google]"`.') from exc

    token_path = data_directory / f"google-{api}-token.json"
    try:
        credentials = Credentials.from_authorized_user_file(str(token_path), [scope]) if token_path.exists() else None
        if credentials and credentials.valid and not credentials.has_scopes([scope]):
            credentials = None
        if not credentials or not credentials.valid:
            if credentials and credentials.expired and credentials.refresh_token:
                credentials.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(str(client_path), [scope])
                credentials = flow.run_local_server(port=0)
            token_path.write_text(credentials.to_json(), encoding="utf-8")
            if os.name != "nt":
                os.chmod(token_path, 0o600)
        return build(api, version, credentials=credentials, cache_discovery=False)
    except (GoogleAuthError, HttpError, OAuth2Error, OSError, ValueError) as exc:
        raise GoogleIntegrationError("Google authorization or API access failed.") from exc


def _execute(request):
    try:
        from googleapiclient.errors import HttpError
    except ImportError as exc:
        raise GoogleIntegrationError('Install Google support with `pip install ".[google]"`.') from exc
    try:
        return request.execute()
    except HttpError as exc:
        raise GoogleIntegrationError("Google authorization or API access failed.") from exc


def _format_event_start(start: dict) -> str:
    if value := start.get("dateTime"):
        when = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
        if when.tzinfo:
            when = when.astimezone()
        return when.strftime("%A, %I:%M %p").lstrip("0")
    if value := start.get("date"):
        return datetime.date.fromisoformat(value).strftime("%A, %B %d")
    return "time unknown"


def calendar_events(data_directory: Path) -> list[tuple[str, str]]:
    service = _service(data_directory, "calendar", "v3", CALENDAR_SCOPE)
    time_min = datetime.datetime.now(datetime.timezone.utc).isoformat()
    response = _execute(service.events().list(
        calendarId="primary",
        timeMin=time_min,
        maxResults=5,
        singleEvents=True,
        orderBy="startTime",
    ))
    return [
        (event.get("summary") or "Untitled event", _format_event_start(event.get("start", {})))
        for event in response.get("items", [])
    ]


def unread_emails(data_directory: Path) -> list[tuple[str, str]]:
    service = _service(data_directory, "gmail", "v1", GMAIL_SCOPE)
    response = _execute(service.users().messages().list(userId="me", q="is:unread", maxResults=5))
    emails = []
    for item in response.get("messages", []):
        message = _execute(service.users().messages().get(
            userId="me",
            id=item["id"],
            format="metadata",
            metadataHeaders=["From", "Subject"],
        ))
        headers = {
            header.get("name", "").lower(): header.get("value", "")
            for header in message.get("payload", {}).get("headers", [])
        }
        emails.append((headers.get("from") or "Unknown sender", headers.get("subject") or "No subject"))
    return emails

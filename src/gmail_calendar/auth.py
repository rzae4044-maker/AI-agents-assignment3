"""Google OAuth credential loader using an external private directory."""

import os
from pathlib import Path

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import Resource, build

SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar",
]


def _get_private_dir() -> Path:
    """Resolve and validate the directory containing Google credential files."""
    load_dotenv(override=False)
    raw_dir = os.environ.get("GOOGLE_PRIVATE_DIR", "").strip()
    if not raw_dir:
        raise RuntimeError(
            "GOOGLE_PRIVATE_DIR environment variable is not set."
        )
    private_dir = Path(raw_dir)
    if not private_dir.is_dir():
        raise FileNotFoundError(
            f"GOOGLE_PRIVATE_DIR does not exist: {private_dir}"
        )
    return private_dir


def _find_client_file(private_dir: Path) -> Path:
    """Verify a Google OAuth client file exists in the private directory."""
    creds_path = private_dir / "credentials.json"
    if creds_path.is_file():
        return creds_path
    matches = sorted(private_dir.glob("client_secret*.json"))
    if matches:
        return matches[0]
    raise FileNotFoundError(
        "No credentials.json or client_secret*.json found in GOOGLE_PRIVATE_DIR."
    )


def load_credentials() -> Credentials:
    """Load and refresh existing OAuth credentials without opening a browser."""
    private_dir = _get_private_dir()
    _find_client_file(private_dir)
    token_path = private_dir / "token.json"
    if not token_path.is_file():
        raise FileNotFoundError("token.json not found in GOOGLE_PRIVATE_DIR.")

    creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        token_path.write_text(creds.to_json(), encoding="utf-8")

    if not creds.valid:
        raise RuntimeError(
            "Google credentials are invalid or expired without a refresh token."
        )
    return creds


def get_gmail_service() -> Resource:
    """Build an authenticated Gmail API service client."""
    return build("gmail", "v1", credentials=load_credentials(), cache_discovery=False)


def get_calendar_service() -> Resource:
    """Build an authenticated Google Calendar API service client."""
    return build(
        "calendar", "v3", credentials=load_credentials(), cache_discovery=False
    )

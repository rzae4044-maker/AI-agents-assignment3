"""Gmail helper functions for searching, reading, and drafting emails."""

import base64
from email.message import EmailMessage
from typing import Any

from gmail_calendar.auth import get_gmail_service


def _extract_headers(headers: list[dict[str, str]], names: set[str]) -> dict[str, str]:
    """Return a lowercase-keyed dict for requested MIME header names."""
    result: dict[str, str] = {}
    for header in headers:
        key = header.get("name", "").lower()
        if key in names and key not in result:
            result[key] = header.get("value", "")
    return result


def _decode_b64url(data: str | None) -> str:
    """Decode base64url-encoded Gmail payload text."""
    if not data:
        return ""
    padded = data + "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(padded.encode("ascii")).decode(
        "utf-8", errors="replace"
    )


def _extract_body(payload: dict[str, Any]) -> str:
    """Recursively extract plain-text body, falling back to HTML if absent."""
    mime_type = payload.get("mimeType", "")
    body_data = payload.get("body", {}).get("data")
    if mime_type == "text/plain" and body_data:
        return _decode_b64url(body_data)

    html_fallback = ""
    if mime_type == "text/html" and body_data:
        html_fallback = _decode_b64url(body_data)

    for part in payload.get("parts", []):
        text = _extract_body(part)
        if text:
            if part.get("mimeType") == "text/plain" or not html_fallback:
                return text
    return html_fallback


def search_emails_impl(query: str, max_results: int = 10) -> list[dict[str, str]]:
    """Search Gmail messages matching a query and return message summaries."""
    limit = max(1, min(int(max_results), 50))
    service = get_gmail_service()
    response = (
        service.users()
        .messages()
        .list(userId="me", q=query, maxResults=limit)
        .execute()
    )
    items = response.get("messages", [])
    results: list[dict[str, str]] = []
    wanted = {"from", "to", "subject", "date"}

    for item in items:
        msg = (
            service.users()
            .messages()
            .get(
                userId="me",
                id=item["id"],
                format="metadata",
                metadataHeaders=["From", "To", "Subject", "Date"],
            )
            .execute()
        )
        headers = _extract_headers(msg.get("payload", {}).get("headers", []), wanted)
        results.append(
            {
                "id": msg.get("id", ""),
                "thread_id": msg.get("threadId", ""),
                "subject": headers.get("subject", ""),
                "from": headers.get("from", ""),
                "to": headers.get("to", ""),
                "date": headers.get("date", ""),
                "snippet": msg.get("snippet", ""),
            }
        )
    return results


def read_email_impl(message_id: str) -> dict[str, str]:
    """Fetch full headers and decoded body for a Gmail message."""
    clean_id = message_id.strip()
    if not clean_id:
        raise ValueError("message_id must not be empty.")
    service = get_gmail_service()
    msg = (
        service.users()
        .messages()
        .get(userId="me", id=clean_id, format="full")
        .execute()
    )
    payload = msg.get("payload", {})
    headers = _extract_headers(
        payload.get("headers", []), {"from", "to", "cc", "subject", "date"}
    )
    return {
        "id": msg.get("id", ""),
        "thread_id": msg.get("threadId", ""),
        "subject": headers.get("subject", ""),
        "from": headers.get("from", ""),
        "to": headers.get("to", ""),
        "cc": headers.get("cc", ""),
        "date": headers.get("date", ""),
        "snippet": msg.get("snippet", ""),
        "body": _extract_body(payload),
    }


def create_draft_impl(to: str, subject: str, body: str) -> dict[str, str]:
    """Create a Gmail draft without sending it."""
    if not to.strip():
        raise ValueError("Recipient address 'to' must not be empty.")
    message = EmailMessage()
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")

    service = get_gmail_service()
    draft = (
        service.users()
        .drafts()
        .create(userId="me", body={"message": {"raw": raw}})
        .execute()
    )
    return {
        "draft_id": draft.get("id", ""),
        "message_id": draft.get("message", {}).get("id", ""),
        "to": to,
        "subject": subject,
        "status": "draft_created",
    }

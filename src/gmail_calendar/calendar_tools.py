"""Google Calendar helper functions using the Asia/Jerusalem time zone."""

from datetime import datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from gmail_calendar.auth import get_calendar_service

TZ_NAME = "Asia/Jerusalem"
TZ = ZoneInfo(TZ_NAME)
WORKDAY_START = time(8, 0)
WORKDAY_END = time(20, 0)


def _parse_iso_datetime(value: str) -> datetime:
    """Parse an ISO 8601 datetime string and normalize it to Asia/Jerusalem."""
    dt = datetime.fromisoformat(value.strip())
    return dt.replace(tzinfo=TZ) if dt.tzinfo is None else dt.astimezone(TZ)


def _merge_busy(intervals: list[tuple[datetime, datetime]]) -> list[tuple[datetime, datetime]]:
    """Sort and merge overlapping busy intervals."""
    if not intervals:
        return []
    ordered = sorted(intervals, key=lambda pair: pair[0])
    merged = [ordered[0]]
    for start, end in ordered[1:]:
        prev_start, prev_end = merged[-1]
        if start <= prev_end:
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged


def _slot_entry(start: datetime, end: datetime) -> dict[str, Any]:
    """Format a free calendar interval as a response dict."""
    return {
        "start": start.isoformat(),
        "end": end.isoformat(),
        "duration_minutes": int((end - start).total_seconds() // 60),
    }


def list_events_impl(days_ahead: int = 7) -> list[dict[str, Any]]:
    """List upcoming primary calendar events for the next N days."""
    if days_ahead < 1:
        raise ValueError("days_ahead must be at least 1.")
    now = datetime.now(TZ)
    end = now + timedelta(days=int(days_ahead))
    service = get_calendar_service()
    response = (
        service.events()
        .list(
            calendarId="primary",
            timeMin=now.isoformat(),
            timeMax=end.isoformat(),
            timeZone=TZ_NAME,
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )
    return [
        {
            "id": ev.get("id", ""),
            "title": ev.get("summary", "(No title)"),
            "start": ev.get("start", {}).get("dateTime") or ev.get("start", {}).get("date", ""),
            "end": ev.get("end", {}).get("dateTime") or ev.get("end", {}).get("date", ""),
            "location": ev.get("location", ""),
            "description": ev.get("description", ""),
            "status": ev.get("status", ""),
        }
        for ev in response.get("items", [])
    ]


def find_free_slots_impl(date: str, duration_minutes: int = 30) -> list[dict[str, Any]]:
    """Find free slots on YYYY-MM-DD between 08:00 and 20:00 Asia/Jerusalem."""
    if duration_minutes <= 0:
        raise ValueError("duration_minutes must be positive.")
    target_date = datetime.strptime(date.strip(), "%Y-%m-%d").date()
    day_start = datetime.combine(target_date, WORKDAY_START, tzinfo=TZ)
    day_end = datetime.combine(target_date, WORKDAY_END, tzinfo=TZ)

    service = get_calendar_service()
    fb = (
        service.freebusy()
        .query(
            body={
                "timeMin": day_start.isoformat(),
                "timeMax": day_end.isoformat(),
                "timeZone": TZ_NAME,
                "items": [{"id": "primary"}],
            }
        )
        .execute()
    )
    raw_busy = fb.get("calendars", {}).get("primary", {}).get("busy", [])
    clipped = [
        (max(day_start, _parse_iso_datetime(b["start"])), min(day_end, _parse_iso_datetime(b["end"])))
        for b in raw_busy
    ]
    clipped = [(s, e) for s, e in clipped if e > s]

    min_delta = timedelta(minutes=int(duration_minutes))
    cursor = day_start
    slots: list[dict[str, Any]] = []
    for b_start, b_end in _merge_busy(clipped):
        if b_start - cursor >= min_delta:
            slots.append(_slot_entry(cursor, b_start))
        cursor = max(cursor, b_end)
    if day_end - cursor >= min_delta:
        slots.append(_slot_entry(cursor, day_end))
    return slots


def create_event_impl(
    title: str, start: str, end: str, description: str = ""
) -> dict[str, str]:
    """Create a Google Calendar event in the Asia/Jerusalem time zone."""
    if not title.strip():
        raise ValueError("title must not be empty.")
    start_dt = _parse_iso_datetime(start)
    end_dt = _parse_iso_datetime(end)
    if end_dt <= start_dt:
        raise ValueError("end must be after start.")

    body = {
        "summary": title,
        "description": description,
        "start": {"dateTime": start_dt.isoformat(), "timeZone": TZ_NAME},
        "end": {"dateTime": end_dt.isoformat(), "timeZone": TZ_NAME},
    }
    created = get_calendar_service().events().insert(calendarId="primary", body=body).execute()
    return {
        "id": created.get("id", ""),
        "title": created.get("summary", title),
        "start": created.get("start", {}).get("dateTime", start_dt.isoformat()),
        "end": created.get("end", {}).get("dateTime", end_dt.isoformat()),
        "html_link": created.get("htmlLink", ""),
        "status": created.get("status", "confirmed"),
    }

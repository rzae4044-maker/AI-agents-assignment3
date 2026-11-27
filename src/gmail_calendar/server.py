"""FastMCP stdio server exposing Gmail and Google Calendar tools."""

from typing import Any

from mcp.server.fastmcp import FastMCP

from gmail_calendar.calendar_tools import (
    create_event_impl,
    find_free_slots_impl,
    list_events_impl,
)
from gmail_calendar.gmail_tools import (
    create_draft_impl,
    read_email_impl,
    search_emails_impl,
)

mcp = FastMCP("gmail-calendar")


@mcp.tool()
def search_emails(query: str, max_results: int = 10) -> list[dict[str, str]]:
    """Search Gmail messages matching a query and return basic email metadata."""
    return search_emails_impl(query=query, max_results=max_results)


@mcp.tool()
def read_email(message_id: str) -> dict[str, str]:
    """Read the full headers and body of a Gmail message by its message ID."""
    return read_email_impl(message_id=message_id)


@mcp.tool()
def create_draft(to: str, subject: str, body: str) -> dict[str, str]:
    """Create a Gmail draft message only without sending it."""
    return create_draft_impl(to=to, subject=subject, body=body)


@mcp.tool()
def list_events(days_ahead: int = 7) -> list[dict[str, Any]]:
    """List upcoming Google Calendar events for the next N days in Asia/Jerusalem."""
    return list_events_impl(days_ahead=days_ahead)


@mcp.tool()
def find_free_slots(date: str, duration_minutes: int = 30) -> list[dict[str, Any]]:
    """Find free calendar slots on YYYY-MM-DD (08:00-20:00 Asia/Jerusalem)."""
    return find_free_slots_impl(date=date, duration_minutes=duration_minutes)


@mcp.tool()
def create_event(
    title: str, start: str, end: str, description: str = ""
) -> dict[str, str]:
    """Create a Google Calendar event using ISO datetimes in Asia/Jerusalem."""
    return create_event_impl(
        title=title, start=start, end=end, description=description
    )


def main() -> None:
    """Run the gmail-calendar MCP server over stdio."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()

# tools/calendar.py
from langchain_core.tools import tool

import calendar_client


@tool
def create_calendar_event(title: str, start_datetime: str, end_datetime: str) -> str:
    """Creates a real event in the user's Google Calendar. Only call this AFTER the user has explicitly confirmed (e.g. said "yes"/"כן"/"מאשר/אוקי/טוב וכו") a specific event you proposed earlier in the conversation - never call it on the first mention of an event. start_datetime and end_datetime must be in ISO 8601 format without timezone offset, e.g. "2026-07-10T15:00:00" (the timezone is fixed separately in calendar_client)."""
    event_link = calendar_client.create_event(title, start_datetime, end_datetime)
    return f"נוצר אירוע ביומן: {title}\n{event_link}"


TOOLS = [create_calendar_event]

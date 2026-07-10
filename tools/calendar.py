# tools/calendar.py
from langchain_core.tools import tool

import calendar_client


@tool
def create_calendar_event(title: str, start_datetime: str, end_datetime: str, recurrence_rule: str = "") -> str:
    """Creates a real event in the user's Google Calendar. Only call this AFTER the user has explicitly confirmed (e.g. said "yes"/"כן"/"מאשר/אוקי/טוב וכו") a specific event you proposed earlier in the conversation - never call it on the first mention of an event. start_datetime and end_datetime must be in ISO 8601 format without timezone offset, e.g. "2026-07-10T15:00:00" (the timezone is fixed separately in calendar_client) - these describe only the FIRST occurrence.

    If the user describes a REPEATING event (e.g. "every Wednesday for the next two months"), do NOT call this tool multiple times with different dates yourself - instead make ONE call and pass recurrence_rule as an RRULE string (iCalendar standard), e.g. "RRULE:FREQ=WEEKLY;BYDAY=WE;UNTIL=20260901T000000Z" for weekly on Wednesdays until Sept 1 2026, or use COUNT instead of UNTIL for a fixed number of occurrences (e.g. "RRULE:FREQ=WEEKLY;BYDAY=WE;COUNT=8"). This creates one real linked series in Google Calendar instead of many separate guessed-date events. Leave recurrence_rule empty ("") for a normal one-time event."""
    event_link = calendar_client.create_event(title, start_datetime, end_datetime, recurrence_rule)
    return f"נוצר אירוע ביומן: {title}\n{event_link}"


@tool
def search_calendar_events(query: str, time_min: str, time_max: str) -> str:
    """Searches the user's Google Calendar for events matching a free-text query (e.g. a person's name or event title) within a time range. Use this whenever the user asks whether they have an event, or before deleting an event, so you can find its ID first. time_min and time_max must be ISO 8601 datetimes WITH a timezone offset for Asia/Jerusalem (e.g. "2026-07-08T00:00:00+03:00"), computed by you based on today's date and the user's phrasing (e.g. "next week"). Each returned event includes an internal id - that id is for YOUR use only (e.g. to call delete_calendar_event afterward); never show the raw id to the user, just describe the event naturally (title and time)."""
    events = calendar_client.list_events(time_min, time_max, query)
    if not events:
        return "לא נמצאו אירועים מתאימים ביומן"

    numbered_events = []
    count = 1
    for event in events:
        numbered_events.append(f"{count}. id: {event['id']} | {event['summary']} | {event['start']}")
        count += 1
    return "\n".join(numbered_events)


@tool
def delete_calendar_event(event_id: str) -> str:
    """Permanently deletes ONE event (or ONE occurrence of a recurring event) from the user's Google Calendar, identified by its id. Before calling this, you MUST have the event's real id from a search_calendar_events call THAT IS LITERALLY VISIBLE in the current conversation messages - never invent, guess, or reconstruct an id from memory of a description. Conversation history only stores your final human-readable replies, never raw tool results, so an id from an earlier turn is NOT available anymore even if you described that event to the user before - if you do not see the exact id string in front of you right now, call search_calendar_events again first, even if you already searched for the same event in a previous turn.

    Recurring events: search_calendar_events returns EACH occurrence of a recurring event as its own separate result with its own id - deleting one id only cancels that single occurrence, the rest of the series is untouched. If the user wants MULTIPLE or ALL matching events deleted (e.g. "delete all my Ronen meetings this month"), call this tool ONCE PER id from the search results, not just the first one - you may make several calls to this tool in the same turn.

    Only call this AFTER the user has explicitly confirmed (e.g. said "yes"/"כן"/"מאשר") that these specific event(s) (by title and time) should be deleted - never call it on the first mention of wanting to delete something."""
    calendar_client.delete_event(event_id)
    return "האירוע נמחק מהיומן"


TOOLS = [create_calendar_event, search_calendar_events, delete_calendar_event]

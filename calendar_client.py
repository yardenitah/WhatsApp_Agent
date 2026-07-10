# calendar_client.py
from googleapiclient.discovery import build

from google_auth import get_google_credentials

CALENDAR_ID = "primary"
TIME_ZONE = "Asia/Jerusalem"
REMINDER_MINUTES_BEFORE = 24 * 60 # one day before the event


def create_event(title: str, start_datetime: str, end_datetime: str, recurrence_rule: str = "") -> str:
    creds = get_google_credentials()
    service = build("calendar", "v3", credentials=creds)

    event_body = {
        "summary": title,
        "start": {"dateTime": start_datetime, "timeZone": TIME_ZONE},
        "end": {"dateTime": end_datetime, "timeZone": TIME_ZONE},
        "reminders": {
            "useDefault": False,
            "overrides": [
                {"method": "popup", "minutes": REMINDER_MINUTES_BEFORE},
            ],
        },
    }
    if recurrence_rule:
        event_body["recurrence"] = [recurrence_rule]

    created_event = service.events().insert(calendarId=CALENDAR_ID, body=event_body).execute()
    return created_event.get("htmlLink", "")


def list_events(time_min: str, time_max: str, query: str = "") -> list[dict]:
    creds = get_google_credentials()
    service = build("calendar", "v3", credentials=creds)

    events_result = service.events().list(
        calendarId=CALENDAR_ID,
        timeMin=time_min,
        timeMax=time_max,
        q=query,
        singleEvents=True,
        orderBy="startTime",
    ).execute()

    raw_events = events_result.get("items", [])

    events = []
    for raw_event in raw_events:
        events.append({
            "id": raw_event.get("id", ""),
            "summary": raw_event.get("summary", ""),
            "start": raw_event.get("start", {}).get("dateTime", ""),
        })
    return events


def delete_event(event_id: str) -> None:
    creds = get_google_credentials()
    service = build("calendar", "v3", credentials=creds)
    service.events().delete(calendarId=CALENDAR_ID, eventId=event_id).execute()

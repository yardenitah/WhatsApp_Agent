# calendar_client.py
from googleapiclient.discovery import build

from google_auth import get_google_credentials

CALENDAR_ID = "primary"
TIME_ZONE = "Asia/Jerusalem"


def create_event(title: str, start_datetime: str, end_datetime: str) -> str:
    creds = get_google_credentials()
    service = build("calendar", "v3", credentials=creds)

    event_body = {
        "summary": title,
        "start": {"dateTime": start_datetime, "timeZone": TIME_ZONE},
        "end": {"dateTime": end_datetime, "timeZone": TIME_ZONE},
    }

    created_event = service.events().insert(calendarId=CALENDAR_ID, body=event_body).execute()
    return created_event.get("htmlLink", "")

# google_auth.py
import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# gmail.readonly: even if this token leaked, it couldn't delete/send email
# calendar.events (not the broader "calendar" scope): can create/edit events
# only, not touch calendar settings or delete the calendar itself
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]


def get_google_credentials() -> Credentials:
    """Returns valid Google API credentials (Gmail + Calendar scopes). Runs the browser consent flow the first time, then reuses a cached token."""
    creds = None
    if os.path.exists("token.json"):
        # reuse the token saved from a previous run, so we don't reopen the browser every time
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            # silent refresh in the background, no browser needed
            creds.refresh(Request())
        else:
            # first run ever: no token exists yet, so open a browser for the user to approve access
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)

        # cache the (new or refreshed) token so next run can skip straight to the reuse path above
        with open("token.json", "w") as token_file:
            token_file.write(creds.to_json())

    return creds

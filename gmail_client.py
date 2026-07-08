# gmail_client.py
import base64

from googleapiclient.discovery import build

from google_auth import get_google_credentials


def _extract_plain_text(payload: dict) -> str:
    # a simple, non-multipart email has its text directly in payload["body"]
    if payload.get("mimeType") == "text/plain" and "data" in payload.get("body", {}):
        raw_data = payload["body"]["data"]
        # Gmail encodes the body as base64url; padding to a multiple of 4 chars is required
        padding = "=" * (-len(raw_data) % 4)
        return base64.urlsafe_b64decode(raw_data + padding).decode("utf-8", errors="replace")

    # a multipart email (e.g. plain text + HTML versions) nests its content under "parts";
    # recurse until a text/plain part is found
    for part in payload.get("parts", []):
        text = _extract_plain_text(part)
        if text:
            return text

    return ""


def search_emails(query: str, max_results: int = 5) -> list[dict]:
    creds = get_google_credentials()
    service = build("gmail", "v1", credentials=creds)

    # q uses the same search syntax as the Gmail search box (e.g. "from:netflix", "receipt")
    # list() only returns message ids/threadIds here, not the actual content
    results = service.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
    message_refs = results.get("messages", [])

    emails = []
    for message_ref in message_refs:
        # a separate call per message is required to get its content;
        # format="metadata" + metadataHeaders=["From"] gives us the snippet and the From
        # header without parsing the full MIME body
        message = service.users().messages().get(
            userId="me", id=message_ref["id"], format="metadata", metadataHeaders=["From"]
        ).execute()

        sender = ""
        headers = message["payload"]["headers"]
        for header in headers:
            if header["name"] == "From":
                sender = header["value"]
                break

        emails.append({"sender": sender, "snippet": message["snippet"]})

    return emails


def get_recent_emails(max_results: int = 15) -> list[dict]:
    creds = get_google_credentials()
    service = build("gmail", "v1", credentials=creds)

    # no keyword filter at all (besides staying in the inbox) - just the most
    # recent messages, in Gmail's default (newest-first) order
    results = service.users().messages().list(userId="me", q="in:inbox", maxResults=max_results).execute()
    message_refs = results.get("messages", [])

    # fetching each message's full body is a separate network call; doing that
    # one at a time for 15+ messages is what caused the slow response that
    # made Twilio time out. A batch request sends them all in ONE HTTP round trip.
    emails_by_request_id = {}

    def handle_batch_response(request_id, response, exception):
        if exception is not None:
            return

        sender = ""
        headers = response["payload"]["headers"]
        for header in headers:
            if header["name"] == "From":
                sender = header["value"]
                break

        body_text = _extract_plain_text(response["payload"])
        emails_by_request_id[request_id] = {"sender": sender, "body": body_text}

    batch = service.new_batch_http_request(callback=handle_batch_response)
    request_id = 0
    for message_ref in message_refs:
        get_request = service.users().messages().get(userId="me", id=message_ref["id"], format="full")
        batch.add(get_request, request_id=str(request_id))
        request_id += 1
    batch.execute()

    # request_id order matches message_refs order (newest first); rebuild in that order
    emails = []
    for i in range(len(message_refs)):
        result = emails_by_request_id.get(str(i))
        if result is not None:
            emails.append(result)

    return emails

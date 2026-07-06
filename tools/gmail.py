# tools/gmail.py
from langchain_core.tools import tool

import gmail_client

# Gmail search is literal keyword matching, not intent-aware, so a narrow query
# can miss relevant emails that use different wording. We fetch a wider candidate
# pool than max_results and let the model filter down to the most relevant ones
# once it sees the actual results.
MIN_CANDIDATE_POOL = 15
MAX_CANDIDATE_POOL = 30
CANDIDATE_POOL_MULTIPLIER = 5


@tool
def read_recent_emails(max_results: int = 15) -> str:
    """Reads the user's most recent inbox emails (newest first), with their FULL body text - no keyword search involved. Each email costs a real network call, so this is SLOW (can take many seconds) - only use it when the question is vague/broad and needs real content understanding (e.g. "did I get rejected from anywhere"), not when the user already gave you a specific, searchable term (a company name, sender, subject) - use search_gmail directly for those, it's much faster. Only fall back to this (or to search_gmail after this) if the first attempt didn't have the answer. Default max_results to 15 unless the user's question suggests you need more."""
    emails = gmail_client.get_recent_emails(max_results)
    if not emails:
        return "לא נמצאו מיילים בתיבה הנכנסת"

    numbered_emails = []
    count = 1
    for email in emails:
        numbered_emails.append(f"{count}. מאת: {email['sender']}\n{email['body']}")
        count += 1

    separator = "\n" + ("-" * 20) + "\n"
    return separator.join(numbered_emails)


@tool
def search_gmail(query: str, max_results: int = 5) -> str:
    # this docstring is what the model reads to decide WHEN and HOW to call this tool
    # (e.g. it teaches the model it can write real Gmail search syntax itself)
    """FAST, TARGETED search - prefer this over read_recent_emails whenever the user gave you a specific searchable term (a company/sender name, a subject keyword, "from X"). Searches the user's Gmail inbox using Gmail search syntax (e.g. 'from:netflix', 'receipt', 'invoice'). Returns short snippets of matching emails, most recent first. If this returns nothing and the question seems like it should have an answer (e.g. a soft-worded rejection that wouldn't match literal keywords), THEN try read_recent_emails as a slower, content-based fallback.

    For general topics (e.g. "job search emails"), do not rely on a single literal word. Build a broad query using OR across likely synonyms and terms in both Hebrew and English, since emails may be written in either language and use varied terminology. For a job search, for example, combine terms such as: application, candidacy, interview, recruiter, applying, "job opportunity", referral, משרה, מועמדות, ראיון, גיוס, "קורות חיים".

    Important Gmail search quirk: any multi-word phrase MUST be wrapped in quotes (e.g. "job opportunity", "קורות חיים"). Without quotes, Gmail treats the words as separate required terms (AND) instead of one phrase, which silently breaks the OR logic of the whole query and can return zero results even when relevant emails exist.

    Unless the user explicitly asks about emails they sent, drafts, or "all mail", always restrict the search to received emails by including "in:inbox" in the query (e.g. "in:inbox (application OR משרה OR ...)"). Without it, a broad OR query can match the user's own sent messages (e.g. cover letters they wrote), which is rarely the intent when they ask what they "received".

    Set max_results to the exact number of emails the user asked for (e.g. "the last 2 emails" -> max_results=2); default to 5 if unspecified. This tool returns more candidate emails than max_results so you can judge relevance yourself; the final reply you compose should pick only the max_results emails that best match the user's actual intent (not just the first ones returned), most recent first. If none of the candidates are clearly relevant, say so plainly instead of guessing."""
    candidate_pool_size = max_results * CANDIDATE_POOL_MULTIPLIER
    if candidate_pool_size < MIN_CANDIDATE_POOL:
        candidate_pool_size = MIN_CANDIDATE_POOL
    if candidate_pool_size > MAX_CANDIDATE_POOL:
        candidate_pool_size = MAX_CANDIDATE_POOL

    # default to inbox-only unless the model already scoped the query itself
    # (e.g. "in:sent", "in:anywhere"), so a broad OR query does not also match
    # the user's own sent messages
    effective_query = query
    if "in:" not in query:
        effective_query = f"in:inbox ({query})"

    emails = gmail_client.search_emails(effective_query, candidate_pool_size)
    if not emails:
        return "לא נמצאו מיילים מתאימים לחיפוש"

    res = format_snippets(emails)
    print(f"🔫🔫🔫 search_gmail result | query={query} effective_query={effective_query} max_results={max_results} candidate_pool_size={candidate_pool_size} res = \n{res}\n\n")

    return res


def format_snippets(emails: list[dict]) -> str:
    numbered_snippets = []
    count = 1
    for email in emails:
        numbered_snippets.append(f"{count}. מאת: {email['sender']}\n{email['snippet']}")
        count += 1

    separator = "\n" + ("-" * 20) + "\n"
    return separator.join(numbered_snippets)


TOOLS = [read_recent_emails, search_gmail]

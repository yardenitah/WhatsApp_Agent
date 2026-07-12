# tools/__init__.py
from .calendar import TOOLS as CALENDAR_TOOLS
from .contacts import TOOLS as CONTACT_TOOLS
from .expenses import TOOLS as EXPENSE_TOOLS
from .gmail import TOOLS as GMAIL_TOOLS

TOOLS = EXPENSE_TOOLS + CONTACT_TOOLS + GMAIL_TOOLS + CALENDAR_TOOLS

# tools that cause an irreversible side effect and must be code-gated behind
# an explicit human confirmation before they are allowed to actually run
SENSITIVE_TOOL_NAMES = ["delete_calendar_event"]

SENSITIVE_TOOLS = []
SAFE_TOOLS = []
for t in TOOLS:
    if t.name in SENSITIVE_TOOL_NAMES:
        SENSITIVE_TOOLS.append(t)
    else:
        SAFE_TOOLS.append(t)

TOOL_MAP = {}
for t in TOOLS:
    TOOL_MAP[t.name] = t

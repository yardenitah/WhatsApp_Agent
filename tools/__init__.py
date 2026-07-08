# tools/__init__.py
from .calendar import TOOLS as CALENDAR_TOOLS
from .contacts import TOOLS as CONTACT_TOOLS
from .expenses import TOOLS as EXPENSE_TOOLS
from .gmail import TOOLS as GMAIL_TOOLS

TOOLS = EXPENSE_TOOLS + CONTACT_TOOLS + GMAIL_TOOLS + CALENDAR_TOOLS

TOOL_MAP = {}
for t in TOOLS:
    TOOL_MAP[t.name] = t

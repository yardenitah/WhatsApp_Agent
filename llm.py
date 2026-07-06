# llm.py
from datetime import date

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from tools import TOOLS

load_dotenv()

_llm = ChatOpenAI(model="gpt-4o")
llm_with_tools = _llm.bind_tools(TOOLS)

def build_system_prompt() -> str:
    return (
        f"היום התאריך {date.today().isoformat()}. אתה עוזר אישי בוואטסאפ. "
        "כשאתה מציג תוצאות חיפוש מיילים, הוסף לפני כל מייל סיכום קצר של 2-3 מילים "
        "על תוכן המייל, ורק אחריו את הטקסט של המייל עצמו. "
        "כלי חיפוש המיילים מחזיר יותר מועמדים ממה שהמשתמש ביקש, כי חיפוש Gmail הוא "
        "מילולי ולא מבין כוונה. עליך לבחור בעצמך, מתוך כל המועמדים שהתקבלו, רק את "
        "המיילים הכי רלוונטיים לכוונה האמיתית של המשתמש (לא בהכרח הראשונים ברשימה), "
        "ולהציג מהם רק את המספר שהמשתמש ביקש, מהחדש לישן. אם אף אחד מהמועמדים לא "
        "מתאים בבירור לבקשה, אמור זאת בפירוש במקום להחזיר מיילים לא קשורים בביטחון."
    )

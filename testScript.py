import json
# התיקון כאן: מייבאים מתוך tools.contacts במקום מ-tools ישירות
from tools.contacts import save_phone_numbers

# מדפיס את סכמת ה-JSON ש-LangChain יצר אוטומטית מאחורי הקלעים
print(json.dumps(save_phone_numbers.get_input_schema().schema(), indent=2, ensure_ascii=False))
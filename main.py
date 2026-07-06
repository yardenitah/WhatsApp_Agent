# main.py
from dotenv import load_dotenv
from fastapi import FastAPI, Request, Response
from twilio.twiml.messaging_response import MessagingResponse

import db
from agent import run_agent

load_dotenv()
db.init_db()

app = FastAPI()


@app.post("/webhook")
async def whatsapp_webhook(request: Request):
    form = await request.form()
    incoming_message = form.get("Body", "")
    sender = form.get("From", "")

    print(f"❤️❤️❤️❤️ Incoming message from {sender}: {incoming_message}\n\n")

    reply = run_agent(sender, incoming_message)

    print(f"🪂🪂🪂 Reply to {sender}: {reply}\n\n")

    twiml = MessagingResponse()
    twiml.message(reply)

    return Response(content=str(twiml), media_type="application/xml")

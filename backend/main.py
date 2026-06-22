import re

from fastapi import FastAPI, Form
from fastapi.responses import PlainTextResponse
from xml.etree.ElementTree import Element, tostring
import uvicorn

from ai_agent import graph, SYSTEM_PROMPT, parse_response

app = FastAPI()

WHATSAPP_MAX_CHARS = 1500


def _prepare_whatsapp_body(body: str) -> str:
    text = body.replace("\u202f", " ").replace("\u2014", "-").replace("\u2013", "-")
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"`(.*?)`", r"\1", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) > WHATSAPP_MAX_CHARS:
        text = text[: WHATSAPP_MAX_CHARS - 3].rstrip() + "..."
    return text


def _twiml_message(body: str) -> PlainTextResponse:
    """Create minimal TwiML <Response><Message>...</Message></Response>"""
    response_el = Element("Response")
    message_el = Element("Message")
    message_el.text = _prepare_whatsapp_body(body)
    response_el.append(message_el)
    xml_bytes = tostring(response_el, encoding="utf-8")
    return PlainTextResponse(content=xml_bytes, media_type="application/xml")


@app.post("/whatsapp_ask")
async def whatsapp_ask(Body: str = Form(...)):
    user_text = Body.strip() if Body else ""
    try:
        inputs = {"messages": [("system", SYSTEM_PROMPT), ("user", user_text)]}
        stream = graph.stream(inputs, stream_mode="updates")
        _, final_response = parse_response(stream)
    except Exception:
        final_response = (
            "I'm here to support you, but something went wrong. Please try again shortly."
        )

    if not final_response:
        final_response = (
            "I'm here to support you, but I couldn't generate a response just now."
        )

    return _twiml_message(final_response)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

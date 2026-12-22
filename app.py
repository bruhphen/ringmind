"""Claude voice calls — webhook server.

Twilio calls this server when someone dials your Twilio number.
Flow per turn:
  1. Twilio transcribes the caller's speech and POSTs it to /voice.
  2. We send the conversation history to Claude (Anthropic API).
  3. We reply with TwiML: <Say> Claude's answer, then <Gather> again.

Run:  python app.py   (then expose port 5000, e.g. `ngrok http 5000`)
"""

import logging
import os

from anthropic import Anthropic, APIError
from dotenv import load_dotenv
from flask import Flask, request
from twilio.twiml.voice_response import Gather, VoiceResponse

from conversation import is_goodbye, trim_history

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("ringmind")

app = Flask(__name__)
client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "300"))
VOICE = os.getenv("TWILIO_VOICE", "Polly.Joanna")
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "You are a friendly voice assistant on a phone call. "
    "Keep every reply short (1-3 sentences), natural, and easy to "
    "understand when spoken aloud. Never use lists, markdown, or emojis.",
)
GREETING = os.getenv("GREETING", "Hello! You're talking to Claude. How can I help?")

# Per-call conversation history: {CallSid: [{"role": ..., "content": ...}]}
# In-memory only — fine for an example, use a database in production.
conversations: dict[str, list[dict]] = {}


def ask_claude(call_sid: str, user_text: str) -> str:
    history = conversations.setdefault(call_sid, [])
    history.append({"role": "user", "content": user_text})
    conversations[call_sid] = history = trim_history(history)
    try:
        response = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=history,
        )
    except APIError:
        log.exception("Claude API error during call %s", call_sid)
        # Never leave the caller in silence: apologise and keep listening.
        history.pop()  # drop the unanswered turn so retry stays clean
        return "Sorry, my brain glitched for a second. Could you say that again?"
    reply = "".join(block.text for block in response.content if block.type == "text")
    history.append({"role": "assistant", "content": reply})
    log.info("call %s | caller: %r | claude: %r", call_sid, user_text, reply)
    return reply


def gather_speech(response: VoiceResponse) -> None:
    """Ask Twilio to listen, then POST the transcript back to /voice."""
    gather = Gather(
        input="speech",
        action="/voice",
        method="POST",
        speech_timeout="auto",
        language=os.getenv("SPEECH_LANGUAGE", "en-US"),
    )
    response.append(gather)


@app.route("/voice", methods=["POST"])
def voice():
    call_sid = request.form.get("CallSid", "unknown")
    speech = (request.form.get("SpeechResult") or "").strip()
    response = VoiceResponse()

    if not speech:
        # First turn of the call (or caller said nothing): greet and listen.
        response.say(GREETING, voice=VOICE)
        gather_speech(response)
        # If the caller stays silent, Twilio falls through to here.
        response.say("I didn't hear anything. Goodbye!", voice=VOICE)
        response.hangup()
        return str(response)

    if is_goodbye(speech):
        response.say("Goodbye! Thanks for calling.", voice=VOICE)
        response.hangup()
        conversations.pop(call_sid, None)
        return str(response)

    reply = ask_claude(call_sid, speech)
    response.say(reply, voice=VOICE)
    gather_speech(response)
    response.say("Still there? I'll hang up now. Goodbye!", voice=VOICE)
    response.hangup()
    return str(response)


@app.route("/health", methods=["GET"])
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))

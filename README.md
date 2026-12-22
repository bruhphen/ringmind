# Ringmind 📞

**Talk to Claude on a real phone call. You dial a number, you speak, Claude answers out loud — like talking to a person.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Ringmind is a small, complete Python project: [Twilio](https://www.twilio.com)
handles the phone call and speech, [Claude](https://www.anthropic.com)
handles the conversation. Build a receptionist for your shop, an English
speaking-practice partner, an interview coach — by changing one line of text.

> **New here from a reel?** You don't need to be a coder. Follow the
> step-by-step walkthrough below, copy-paste each command exactly, and
> you'll be talking to Claude on your phone in about 15 minutes.

---

## What you will get

A phone number you can call any time:

```
You:    "Hi, what are your opening hours?"
Claude: "We're open 9 AM to 8 PM, Monday to Saturday. Want me to book you in?"
You:    "Yes, tomorrow at 11."
Claude: "Done — see you tomorrow at 11. Anything else?"
```

Claude can also **call you**: `python call.py +91XXXXXXXXXX` and your phone rings.

---

## How it works

```mermaid
sequenceDiagram
    participant You as Your phone
    participant T as Twilio
    participant R as Ringmind (this code)
    participant C as Claude API
    You->>T: Call the number, speak
    T->>R: Webhook with your words as text
    R->>C: Conversation history + your words
    C-->>R: Reply text
    R-->>T: TwiML: "say this, then listen again"
    T-->>You: Spoken reply
```

Twilio transcribes your speech and speaks Claude's reply, so there is no
audio processing code to write. Conversation memory is kept per call.

---

## Beginner walkthrough (15 minutes)

### Step 0 — What you need

- A computer with [Python 3.10+](https://www.python.org/downloads/) installed
- An [Anthropic API key](https://console.anthropic.com) (Claude)
- A free [Twilio account](https://www.twilio.com/try-twilio) (phone number)

### Step 1 — Download the code

```bash
git clone https://github.com/bruhphen/ringmind
cd ringmind
pip install -r requirements.txt
```

No git? Click the green **Code** button on GitHub → **Download ZIP**,
unzip it, and open a terminal in that folder.

### Step 2 — Add your keys

```bash
cp .env.example .env
```

Open `.env` in any text editor and fill in:

| Setting | Where to get it |
|---|---|
| `ANTHROPIC_API_KEY` | console.anthropic.com → API Keys |
| `TWILIO_ACCOUNT_SID` | Twilio Console home page |
| `TWILIO_AUTH_TOKEN` | Twilio Console home page |
| `TWILIO_PHONE_NUMBER` | Twilio → Phone Numbers → get a trial number |
| `PUBLIC_URL` | Filled in Step 4 |

⚠️ Never share your `.env` file or upload it anywhere. It contains secrets.

### Step 3 — Start the server

```bash
python app.py
```

You should see it listening on port 5000. Leave this terminal open.

### Step 4 — Let Twilio reach your computer

Twilio is on the internet; your laptop is not (yet). In a **second**
terminal, install and run [ngrok](https://ngrok.com/download):

```bash
ngrok http 5000
```

Copy the `https://....ngrok-free.app` URL it shows. Put it in `.env` as
`PUBLIC_URL` (no trailing slash), then restart `python app.py`.

### Step 5 — Connect your Twilio number

In Twilio Console → Phone Numbers → your number → **Voice Configuration** →
"A call comes in" → Webhook → paste:

```
https://YOUR-NGROK-URL/voice
```

Save. Now **call your Twilio number from your phone** and say hello. 🎉

### Step 6 (optional) — Make Claude call you

```bash
python call.py +91XXXXXXXXXX
```

Use your number in international format (`+91` for India).

---

## Make it yours: personalities

Change `SYSTEM_PROMPT` in `.env` and restart. Ready-made prompts are in
[`examples/prompts.md`](examples/prompts.md) — receptionist, English
practice, interview coach, Hindi assistant. Example:

```
SYSTEM_PROMPT=You are the receptionist for Sunrise Dental Clinic. Answer questions about opening hours (9 AM to 8 PM, Monday to Saturday) and booking. Keep replies to 1-2 short sentences. Never use lists or markdown.
GREETING=Hello, Sunrise Dental Clinic. How can I help you?
```

## Configuration reference

| Variable | Default | Meaning |
|---|---|---|
| `ANTHROPIC_API_KEY` | — (required) | Your Claude API key |
| `CLAUDE_MODEL` | `claude-sonnet-4-5` | Which Claude model answers |
| `MAX_TOKENS` | `300` | Max reply length (short = phone-friendly) |
| `TWILIO_ACCOUNT_SID` / `TWILIO_AUTH_TOKEN` | — (required) | Twilio credentials |
| `TWILIO_PHONE_NUMBER` | — (required for outbound) | Your Twilio number |
| `PUBLIC_URL` | — (required for outbound) | Public URL of this server |
| `TWILIO_VOICE` | `Polly.Joanna` | Speaking voice ([Twilio voice list](https://www.twilio.com/docs/voice/twiml/say/text-speech)) |
| `SPEECH_LANGUAGE` | `en-US` | Listening language, e.g. `hi-IN` for Hindi |
| `GREETING` | friendly hello | First line Claude speaks |
| `SYSTEM_PROMPT` | friendly assistant | Claude's personality/instructions |
| `PORT` | `5000` | Server port |

---

## Honest costs & limits

- **Not free to run.** Twilio charges roughly $0.01–0.03 per call minute
  (varies by country) plus ~$1/month for the number; Claude charges per
  token. A 5-minute test call costs a few cents.
- **Twilio trial accounts** can only call numbers you verified, and play a
  trial message first. Add funds to remove both limits.
- Speech recognition is Twilio's — short, clear sentences work best.
  Strong background noise hurts.
- Claude waits for you to finish speaking (no interruptions/barge-in).
- Call memory lives in RAM: restart the server and past calls are forgotten.
  That's fine for personal use; a business deployment wants a database.

---

## Common mistakes

| Problem | Fix |
|---|---|
| Call connects but silence / error tone | Webhook URL wrong. It must end with `/voice` and use the current ngrok URL (it changes every restart on free ngrok). |
| `KeyError: 'ANTHROPIC_API_KEY'` | You skipped Step 2, or `.env` is named `.env.txt` (Windows hides extensions). |
| Claude calls but trial message plays | Normal on Twilio trial. Verify your number in Twilio Console, or upgrade. |
| Claude's replies are long essays | Your `SYSTEM_PROMPT` lost the "short sentences" rule. Put it back. |
| Hindi not understood | Set `SPEECH_LANGUAGE=hi-IN` and use a Hindi-capable voice. |
| Works once, then stops | ngrok free URL changed or terminal closed. Restart ngrok, update Twilio webhook + `PUBLIC_URL`. |

## FAQ

**Can it answer my real business number?**
Yes — forward your number to Twilio, or buy a Twilio number and advertise
that. For production, host the server somewhere always-on (a small VPS or
cloud service) instead of ngrok.

**Which languages work?**
Any language Twilio speech recognition + voices support, and Claude is
strong in Hindi, Spanish, and many others. Set `SPEECH_LANGUAGE` to match.

**Can Claude book appointments / check my database?**
Not out of the box. That needs tool use + your own backend. The code is
small on purpose so you can add it — `ask_claude()` in `app.py` is where
tools would plug in.

**Is my API key safe?**
It stays in your `.env` on your machine. `.gitignore` already excludes it.

## Roadmap

- [ ] Optional call transcript saving (file/SQLite)
- [ ] Tool-use example (check calendar, book appointment)
- [ ] WhatsApp voice-note variant

## Tests

```bash
python -m unittest discover tests
```

## License

MIT — do what you want with it.

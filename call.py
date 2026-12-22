"""Make Claude call you.

Usage:  python call.py +91XXXXXXXXXX

Twilio dials the number; when you pick up, Twilio fetches your
server's /voice webhook (PUBLIC_URL) and the conversation starts.
Your app.py server must be running and publicly reachable.
"""

import os
import sys

from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv()


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python call.py +91XXXXXXXXXX  (number in E.164 format)")
        sys.exit(1)

    to_number = sys.argv[1]
    client = Client(os.environ["TWILIO_ACCOUNT_SID"], os.environ["TWILIO_AUTH_TOKEN"])
    call = client.calls.create(
        to=to_number,
        from_=os.environ["TWILIO_PHONE_NUMBER"],
        url=os.environ["PUBLIC_URL"].rstrip("/") + "/voice",
    )
    print(f"Calling {to_number} ... call SID: {call.sid}")


if __name__ == "__main__":
    main()

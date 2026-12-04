"""Task 191: one turn through the agent service, serve.py, as the chat page makes it, with each server-sent event
written as it arrives, with the milliseconds since the visitor's message was sent.

  uv run python runs/task-191-turn.py <the service's base URL> "<the visitor's message>"

It opens a conversation (POST /conversations), sends the message (POST /conversations/<id>/messages) and prints each
event of the turn's stream until the stream ends. It makes no Claude API call itself: the service does.
"""
import http.client
import json
import sys
import time
from urllib.parse import urlsplit


def main(base, text):
    url = urlsplit(base)
    conn = http.client.HTTPConnection(url.hostname, url.port, timeout=120)
    conn.request("POST", "/conversations")
    conversation_id = json.loads(conn.getresponse().read())["id"]
    conn = http.client.HTTPConnection(url.hostname, url.port, timeout=120)
    sent = time.monotonic()
    conn.request("POST", f"/conversations/{conversation_id}/messages", body=json.dumps({"text": text}),
                 headers={"Content-Type": "application/json"})
    response = conn.getresponse()
    print(f"HTTP {response.status} {response.getheader('Content-Type')}")
    while line := response.readline():
        line = line.decode().rstrip("\n")
        if line:
            print(f"{(time.monotonic() - sent) * 1000:7.0f} ms  {line}")


if __name__ == "__main__":
    main(*sys.argv[1:])

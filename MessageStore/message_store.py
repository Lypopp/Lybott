import json
import os
import random

MESSAGES_FILE: str = os.path.join(os.path.dirname(__file__), "messages.jsonl")

messages: list[str] = []


def load_messages() -> None:
    if not os.path.exists(MESSAGES_FILE):
        return
    with open(MESSAGES_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                messages.append(json.loads(line))


def store_message(text: str) -> None:
    messages.append(text)
    with open(MESSAGES_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(text, ensure_ascii=False) + "\n")


def get_random_message() -> dict[str, str] | None:
    if not messages:
        return None
    return random.choice(messages)


load_messages()
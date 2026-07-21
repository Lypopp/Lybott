import json
import os

COMMANDS_FILE: str = os.path.join(os.path.dirname(__file__), "static_commands.json")


def load_commands() -> dict[str, str]:
    if not os.path.exists(COMMANDS_FILE):
        return {}
    with open(COMMANDS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_commands(commands_dict: dict[str, str]) -> None:
    with open(COMMANDS_FILE, "w", encoding="utf-8") as f:
        json.dump(commands_dict, f, ensure_ascii=False, indent=4)


static_commands: dict[str, str] = load_commands()

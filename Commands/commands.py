from twitchAPI.chat import ChatCommand
from config import send_message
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


async def handle_static_command(cmd: ChatCommand) -> None:
    """Generic handler shared by every static command registered from the file."""
    response: str | None = static_commands.get(cmd.name)
    if response:
        await send_message(response)


async def reply(cmd: ChatCommand) -> None:
    await send_message(f'{cmd.parameter}')


async def add_cmd(cmd: ChatCommand) -> None:
    if not cmd.parameter or len(cmd.parameter.split(maxsplit=1)) < 2:
        await send_message("Usage: !addcmd <nom> <texte>")
        return

    name: str
    text: str
    name, text = cmd.parameter.split(maxsplit=1)
    name = name.lstrip("!").lower()

    static_commands[name] = text
    save_commands(static_commands)

    cmd.chat.register_command(name, handle_static_command)

    await send_message(f"Commande !{name} ajoutée/modifiée !")
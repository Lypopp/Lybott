import json
import os
from twitchio.ext import commands

COMMANDS_FILE: str = os.path.join(os.path.dirname(__file__), "command_list.json")


# Load the commands in the command_list file to a dictionary
def load_commands_dict() -> dict[str, str]:
    if not os.path.exists(COMMANDS_FILE):
        return {}
    with open(COMMANDS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


# Create a command for the bot with a name and a response
def create_static_command(name: str, response: str) -> commands.Command:
    async def callback(ctx: commands.Context) -> None:
        await ctx.send(response)

    return commands.Command(callback, name=name)


# Create all the commands for the bot present in the command_list file
def create_static_commands() -> list[commands.Command]:
    static_commands: dict[str, str] = load_commands_dict()
    cmds = [None] * len(static_commands.keys())
    for i, (name, response) in enumerate(static_commands.items()):
        cmds[i] = create_static_command(name, response)
    return cmds


# Add a command to the command_list file and returns a command for the bot
def add_dict_command(command_name : str, command_response : str) -> commands.Command:
    commands_dict : dict[str, str] = load_commands_dict()
    if command_name in commands_dict.keys():
        return None
    commands_dict[command_name] = command_response
    with open(COMMANDS_FILE, "w", encoding="utf-8") as f:
        json.dump(commands_dict, f, ensure_ascii=False, indent=4)
    return create_static_command(command_name, command_response)

from twitchAPI.chat import ChatCommand

ONLYFANS_TEXT = "ratio"

STATIC_COMMANDS = {
    "discord": "N'hésite pas à rejoindre le discord : https://discord.gg/JR98rpce9U",
    "of": ONLYFANS_TEXT,
    "onlyfans": ONLYFANS_TEXT,
    "pb": "Non la commande c'est !personalbest",
    "pbs": "Mes pbs : Tp any% dusk : 2:38:51, botw Great Plateau : 20:06, skyward sword emu : 1:35:32",
    "personal-bests": "T'as cru la commande allait être aussi longue ? Essaye !pbs. Je te jure cette fois-ci c'est la bonne commande",
    "personalbest": "Il manque un s c'est !personalbests !",
    "personalbests": "Presque ! Il manque un tiret ! Essaye !personal-bests",
}

async def handle_static_command(cmd):
    """Generic handler for static text-reply commands."""
    response = STATIC_COMMANDS.get(cmd.name)
    if response:
        await cmd.reply(response)

# this will be called whenever the !reply command is issued
async def reply(cmd: ChatCommand):
    if len(cmd.parameter) == 0:
        await cmd.reply('you did not tell me what to reply with')
    else:
        await cmd.reply(f'{cmd.parameter}')

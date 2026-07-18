from twitchAPI.chat import ChatCommand


# this will be called whenever the !reply command is issued
async def reply(cmd: ChatCommand):
    if len(cmd.parameter) == 0:
        await cmd.reply('you did not tell me what to reply with')
    else:
        await cmd.reply(f'{cmd.user.name}: {cmd.parameter}')

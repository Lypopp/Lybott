from twitchAPI.twitch import Twitch
from twitchAPI.oauth import UserAuthenticator
from twitchAPI.type import AuthScope, ChatEvent
from twitchAPI.chat import Chat
from twitchAPI.eventsub.websocket import EventSubWebsocket
from twitchAPI.helper import first
from twitchAPI.object.api import TwitchUser
import Commands.commands as commands
import Events.events as events
import asyncio
import config as config


async def run() -> None:
    # --- Connection to bot account ---
    bot_twitch: Twitch = await Twitch(config.APP_ID, config.APP_SECRET)
    bot_scopes: list[AuthScope] = config.BOT_SCOPE
    bot_auth: UserAuthenticator = UserAuthenticator(bot_twitch, bot_scopes)
    bot_token: str
    bot_refresh: str
    bot_token, bot_refresh = await bot_auth.authenticate()
    await bot_twitch.set_user_authentication(
        bot_token, bot_scopes, bot_refresh
    )

    # Register information to config
    config.bot_twitch = bot_twitch

    # chat events
    chat: Chat = await Chat(bot_twitch)
    chat.register_event(ChatEvent.READY, events.on_ready)
    chat.register_event(ChatEvent.MESSAGE, events.on_message)
    chat.register_event(ChatEvent.SUB, events.on_sub)

    # chat commands
    chat.register_command('reply', commands.reply)
    chat.register_command('addcmd', commands.add_cmd)
    cmd_name: str
    for cmd_name in commands.static_commands:
        chat.register_command(cmd_name, commands.handle_static_command)

    # eventsub
    eventsub: EventSubWebsocket = EventSubWebsocket(bot_twitch)
    eventsub.start()
    await eventsub.listen_channel_points_custom_reward_redemption_add(
        config.BOT_ID, events.on_reward_redeemed
    )

    chat.start()

    try:
        input('press ENTER to stop\n')
    finally:
        chat.stop()
        await eventsub.stop()
        await bot_twitch.close()


asyncio.run(run())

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
import Main.globals as globals


async def run() -> None:
    # --- Bot account: for chat ---
    bot_twitch: Twitch = await Twitch(globals.APP_ID, globals.APP_SECRET)
    bot_scopes: list[AuthScope] = [AuthScope.CHAT_READ, AuthScope.CHAT_EDIT]
    bot_auth: UserAuthenticator = UserAuthenticator(bot_twitch, bot_scopes)
    bot_token: str
    bot_refresh: str
    bot_token, bot_refresh = await bot_auth.authenticate()
    await bot_twitch.set_user_authentication(bot_token, bot_scopes, bot_refresh)

    # --- Broadcaster account: for EventSub / channel points ---
    broadcaster_twitch: Twitch = await Twitch(globals.APP_ID, globals.APP_SECRET)
    broadcaster_scopes: list[AuthScope] = [AuthScope.CHANNEL_READ_REDEMPTIONS]
    broadcaster_auth: UserAuthenticator = UserAuthenticator(broadcaster_twitch, broadcaster_scopes)
    broadcaster_token: str
    broadcaster_refresh: str
    broadcaster_token, broadcaster_refresh = await broadcaster_auth.authenticate()
    await broadcaster_twitch.set_user_authentication(
        broadcaster_token, broadcaster_scopes, broadcaster_refresh
    )

    user: TwitchUser = await first(broadcaster_twitch.get_users())
    broadcaster_id: str = user.id

    # chat events uses the bot's identity
    chat: Chat = await Chat(bot_twitch)
    chat.register_event(ChatEvent.READY, events.on_ready)
    chat.register_event(ChatEvent.MESSAGE, events.on_message)
    chat.register_event(ChatEvent.SUB, events.on_sub)

    # chat commands uses the bot's identity
    chat.register_command('reply', commands.reply)
    chat.register_command('addcmd', commands.add_cmd)

    cmd_name: str
    for cmd_name in commands.static_commands:
        chat.register_command(cmd_name, commands.handle_static_command)

    # eventsub uses the broadcaster's identity
    eventsub: EventSubWebsocket = EventSubWebsocket(broadcaster_twitch)
    eventsub.start()
    await eventsub.listen_channel_points_custom_reward_redemption_add(
        broadcaster_id, events.on_reward_redeemed
    )

    chat.start()

    try:
        input('press ENTER to stop\n')
    finally:
        chat.stop()
        await eventsub.stop()
        await bot_twitch.close()
        await broadcaster_twitch.close()


asyncio.run(run())
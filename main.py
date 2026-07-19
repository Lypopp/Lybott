from twitchAPI.twitch import Twitch
from twitchAPI.oauth import UserAuthenticator
from twitchAPI.type import AuthScope, ChatEvent
from twitchAPI.chat import Chat
from twitchAPI.eventsub.websocket import EventSubWebsocket
from twitchAPI.helper import first
import commands
import events
import asyncio
import globals


# this is where we set up the bot
async def run():
    # --- Bot account: for chat ---
    bot_twitch = await Twitch(globals.APP_ID, globals.APP_SECRET)
    bot_auth = UserAuthenticator(bot_twitch, [AuthScope.CHAT_READ, AuthScope.CHAT_EDIT])
    bot_token, bot_refresh = await bot_auth.authenticate()
    await bot_twitch.set_user_authentication(bot_token, [AuthScope.CHAT_READ, AuthScope.CHAT_EDIT], bot_refresh)

    # --- Broadcaster account: for EventSub / channel points ---
    broadcaster_twitch = await Twitch(globals.APP_ID, globals.APP_SECRET)
    broadcaster_auth = UserAuthenticator(broadcaster_twitch, [AuthScope.CHANNEL_READ_REDEMPTIONS])
    broadcaster_token, broadcaster_refresh = await broadcaster_auth.authenticate()
    await broadcaster_twitch.set_user_authentication(
        broadcaster_token, [AuthScope.CHANNEL_READ_REDEMPTIONS], broadcaster_refresh
    )

    user = await first(broadcaster_twitch.get_users())  # gets the authenticated broadcaster
    broadcaster_id = user.id

    # chat events uses the bot's identity
    chat = await Chat(bot_twitch)
    chat.register_event(ChatEvent.READY, events.on_ready)
    chat.register_event(ChatEvent.MESSAGE, events.on_message)
    chat.register_event(ChatEvent.SUB, events.on_sub)

    # chat commands uses the bot's identity
    chat.register_command('reply', commands.reply)
    for cmd_name in commands.STATIC_COMMANDS:
        chat.register_command(cmd_name, commands.handle_static_command)

    # eventsub uses the broadcaster's identity
    eventsub = EventSubWebsocket(broadcaster_twitch)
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


# lets run our setup
asyncio.run(run())

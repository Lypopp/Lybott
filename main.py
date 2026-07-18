from twitchAPI.twitch import Twitch
from twitchAPI.oauth import UserAuthenticator
from twitchAPI.type import ChatEvent
from twitchAPI.chat import Chat
from twitchAPI.eventsub.websocket import EventSubWebsocket
from twitchAPI.helper import first
import commands
import events
import asyncio
import globals


# this is where we set up the bot
async def run():
    # set up twitch api instance and add user authentication with some scopes
    twitch = await Twitch(globals.APP_ID, globals.APP_SECRET)
    auth = UserAuthenticator(twitch, globals.USER_SCOPE)
    token, refresh_token = await auth.authenticate()
    await twitch.set_user_authentication(
        token,
        globals.USER_SCOPE,
        refresh_token
    )

    # get the broadcaster's user ID (needed for EventSub)
    user = await first(twitch.get_users(logins=globals.TARGET_CHANNEL))
    broadcaster_id = user.id

    # create chat instance
    chat = await Chat(twitch)

    # set up EventSub for channel point redemptions
    eventsub = EventSubWebsocket(twitch)
    eventsub.start()
    await eventsub.listen_channel_points_custom_reward_redemption_add(
        broadcaster_id, events.on_reward_redeemed
    )

    # registering events
    chat.register_event(ChatEvent.READY, events.on_ready)
    chat.register_event(ChatEvent.MESSAGE, events.on_message)
    chat.register_event(ChatEvent.SUB, events.on_sub)

    # registering commands
    chat.register_command('reply', commands.reply)

    # we are done with our setup, lets start this bot up!
    chat.start()

    # lets run till we press enter in the console
    try:
        input('press ENTER to stop\n')
    finally:
        # now we can close the chat bot and the twitch api client
        chat.stop()
        await twitch.close()


# lets run our setup
asyncio.run(run())

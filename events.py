from twitchAPI.chat import ChatMessage, ChatSub, EventData
import os


# this will be called when the event READY is triggered,
# which will be on bot start
async def on_ready(ready_event: EventData):
    print('Bot is ready for work, joining channels')
    # join our target channel, if you want to join multiple, either call join
    # for each individually or even better pass a list of channels as the
    # argument
    TARGET_CHANNEL = os.getenv("TARGET_CHANNEL")
    await ready_event.chat.join_room(TARGET_CHANNEL)
    # you can do other bot initialization things in here


# this will be called whenever someone subscribes to a channel
async def on_sub(sub: ChatSub):
    print(f'New subscription in {sub.room.name}:\\n'
          f'  Type: {sub.sub_plan}\\n'
          f'  Message: {sub.sub_message}')


# this will be called whenever a message in a channel was send by either the
# bot OR another user
async def on_message(msg: ChatMessage):
    print(f'in {msg.room.name}, {msg.user.name} said: {msg.text}')


async def on_reward_redeemed(data: dict):
    # data is a ChannelPointsCustomRewardRedemptionAddEvent
    event = data.event
    print(f"{event.user_name} redeemed '{event.reward.title}'!")
    if event.user_input:
        print(f"They said: {event.user_input}")

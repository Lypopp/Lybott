from twitchAPI.chat import ChatMessage, ChatSub, EventData
from twitchAPI.object.eventsub import ChannelPointsCustomRewardRedemptionAddEvent
import os


async def on_ready(ready_event: EventData) -> None:
    print('Bot is ready for work, joining channels')
    target_channel: str | None = os.getenv("TARGET_CHANNEL")
    await ready_event.chat.join_room(target_channel)


async def on_sub(sub: ChatSub) -> None:
    print(f'New subscription in {sub.room.name}:\n'
          f'  Type: {sub.sub_plan}\n'
          f'  Message: {sub.sub_message}')


async def on_message(msg: ChatMessage) -> None:
    print(f'in {msg.room.name}, {msg.user.name} said: {msg.text}')


async def on_reward_redeemed(data: ChannelPointsCustomRewardRedemptionAddEvent) -> None:
    event = data.event
    print(f"{event.user_name} redeemed '{event.reward.title}'!")
    if event.user_input:
        print(f"They said: {event.user_input}")
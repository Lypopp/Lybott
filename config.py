from twitchAPI.type import AuthScope
from dotenv import load_dotenv
from twitchAPI.twitch import Twitch
import os

load_dotenv()

APP_ID: str = os.getenv("CLIENT_ID")
APP_SECRET: str = os.getenv("CLIENT_SECRET")
TARGET_CHANNEL = os.getenv("TARGET_CHANNEL")
BROADCASTER_ID = os.getenv("BROADCASTER_ID")
BOT_ID = os.getenv("BOT_ID")
BOT_SCOPE = [
    AuthScope.CHAT_READ,
    AuthScope.CHANNEL_READ_REDEMPTIONS,
    AuthScope.CHANNEL_BOT,
    AuthScope.USER_WRITE_CHAT,
]

# populated at startup in main.py, then used by send_message
# app_twitch: Twitch | None = None
bot_twitch: Twitch | None = None


async def send_message(text: str) -> None:
    """Send a chat message via the Send Chat Message API, using the App Access Token.
    This is what gives the bot the Chat Bot Badge, unlike IRC-based .reply()."""
    await bot_twitch.send_chat_message(
        broadcaster_id=BROADCASTER_ID,
        sender_id=BOT_ID,
        message=text,
    )
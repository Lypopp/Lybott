from twitchAPI.type import AuthScope
from dotenv import load_dotenv
import os

load_dotenv()

APP_ID = os.getenv("CLIENT_ID")
APP_SECRET = os.getenv("CLIENT_SECRET")
TARGET_CHANNEL = os.getenv("TARGET_CHANNEL")
USER_SCOPE = [
    AuthScope.CHAT_READ,
    AuthScope.CHAT_EDIT,
    AuthScope.CHANNEL_READ_REDEMPTIONS
]

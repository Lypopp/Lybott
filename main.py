import config
import asyncio
import logging
import twitchio
from twitchio import eventsub
from twitchio.ext import commands
from StaticCmd.command_manager import static_commands, save_commands
from utils import contains_any_word

LOGGER: logging.Logger = logging.getLogger("Bot")

class Bot(commands.Bot):

    def __init__(self) -> None:
        super().__init__(
            client_id=config.CLIENT_ID,
            client_secret=config.CLIENT_SECRET,
            bot_id=config.BOT_ID,
            owner_id=config.OWNER_ID,
            prefix="!"
        )

    # Do some async setup, as an example we will load a component and subscribe to some events...
    # Passing the bot to the component is completely optional...
    async def setup_hook(self) -> None:
        await self.add_component(SimpleCommands(self))

        payload = eventsub.ChatMessageSubscription(broadcaster_user_id=self.owner_id, user_id=self.bot_id)
        try:
            await self.subscribe_websocket(payload=payload)
        except Exception as e:
            LOGGER.warning("Subscribe failed — authorize both accounts first: %s", e)

        LOGGER.info("Finished setup hook!")

    async def event_ready(self) -> None:
        LOGGER.info("Successfully logged in as: %s", self.bot_id)

class SimpleCommands(commands.Component):

    def __init__(self, bot: Bot) -> None:
        self.bot = bot
    
    # ---------- EVENTS ---------- #

    # Message event
    @commands.Component.listener()
    async def event_message(self, payload: twitchio.ChatMessage) -> None:
        print(f"{payload.chatter.name}: {payload.text}")

        if payload.chatter.id == self.bot.bot_id:
            return
        
        if contains_any_word(payload.text, {"pourquoi", "pk", "pq"}):
            await payload.broadcaster.send_message(sender=self.bot.bot_id, message="Parce que feur")

        if contains_any_word(payload.text, {"pogchamp"}):
            await payload.broadcaster.send_message(sender=self.bot.bot_id, message="PogChamp")

        if payload.text.startswith("!"):
            parts = payload.text[1:].split(maxsplit=1)
            if parts:
                response = static_commands.get(parts[0].lower())
                if response:
                    await payload.broadcaster.send_message(sender=self.bot.bot_id, message=response)

    # Custom redeem event
    @commands.Component.listener()
    async def event_custom_redemption_add(self, payload: twitchio.ChannelPointsRedemptionAdd) -> None:
        print(f"{payload.user.name} redeemed '{payload.reward.title}'!")
        if payload.user_input:
            print(f"They said: {payload.user_input}")
    
    # ---------- COMMANDS ---------- #

    # Reply Command
    @commands.command()
    async def reply(self, ctx: commands.Context, *, message: str) -> None:
        """!reply <message>"""
        await ctx.reply(message)

    # AddCmd command
    @commands.command(name="addcmd")
    async def add_cmd(self, ctx: commands.Context, *, message: str) -> None:
        """!addcmd <nom> <texte>"""
        parts = message.split(maxsplit=1)
        if len(parts) < 2:
            await ctx.reply("Usage: !addcmd <nom> <texte>")
            return

        name, text = parts
        name = name.lstrip("!").lower()

        static_commands[name] = text
        save_commands(static_commands)

        await ctx.reply(f"Commande !{name} ajoutée/modifiée !")


def main() -> None:
    # Setup logging, this is optional, however a nice to have...
    twitchio.utils.setup_logging(level=logging.INFO)

    async def runner() -> None:
        async with Bot() as bot:
            await bot.start()

    try:
        asyncio.run(runner())
    except KeyboardInterrupt:
        LOGGER.warning("Shutting down due to Keyboard Interrupt...")

if __name__ == "__main__":
    main()
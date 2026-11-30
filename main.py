import config
import asyncio
import logging
import twitchio
import random
from datetime import datetime
from twitchio import eventsub
from twitchio.ext import commands
from StaticCmd.command_manager import create_static_commands, add_dict_command
from twitchio.ext.commands import CommandNotFound
from utils import contains_any_word
from LurkTracker import lurk_manager
from MessageStore import message_store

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

    async def setup_hook(self) -> None:
        await self.add_component(SimpleCommands(self))

        subs = [
            eventsub.ChatMessageSubscription(broadcaster_user_id=self.owner_id, user_id=self.bot_id),
            eventsub.ChannelPointsRedeemAddSubscription(broadcaster_user_id=self.owner_id),
            eventsub.ChannelFollowSubscription(broadcaster_user_id=self.owner_id, moderator_user_id=self.bot_id),
            eventsub.ChannelRaidSubscription(to_broadcaster_user_id=self.owner_id),
            eventsub.StreamOfflineSubscription(broadcaster_user_id=self.owner_id),
            eventsub.StreamOnlineSubscription(broadcaster_user_id=self.owner_id),
        ]

        for payload in subs:
            try:
                await self.subscribe_websocket(payload=payload)
            except Exception as e:
                LOGGER.warning("Subscribe failed for %s: %s", payload, e)

        cmds = create_static_commands()
        for cmd in cmds:
            self.add_command(cmd)

        LOGGER.info("Finished setup hook!")

    async def event_command_error(self, payload: commands.CommandErrorPayload) -> None:
        if isinstance(payload.exception, CommandNotFound):
            response = "Dsl je ne connais pas cette commande lypoppIdk"
            await payload.context.broadcaster.send_message(sender=self.bot_id, message=response)
            return
        LOGGER.error("Unhandled command error: %s", payload.exception)

    async def event_ready(self) -> None:
        LOGGER.info("Successfully logged in as: %s", self.bot_id)

class SimpleCommands(commands.Component):

    def __init__(self, bot: Bot) -> None:
        self.bot = bot


    # ---------------------------------------------------- #
    # ---------------------- EVENTS ---------------------- #
    # ---------------------------------------------------- #

    # Message event
    @commands.Component.listener()
    async def event_message(self, payload: twitchio.ChatMessage) -> None:
        print(f"{payload.chatter.display_name}: {payload.text}")

        # Don't take bot in account
        if payload.chatter.id == self.bot.bot_id:
            return

        # Stopping lurk
        if not payload.text.lower().startswith("!lurk"):
            lurk_manager.stop_lurk(payload.chatter.id)

        # Feur
        if contains_any_word(payload.text, {"pourquoi", "pk", "pq"}):
            await payload.broadcaster.send_message(sender=self.bot.bot_id, message="lypoppUhm Parce que feur")

        # PogChamp
        if contains_any_word(payload.text, {"pogchamp"}):
            await payload.broadcaster.send_message(sender=self.bot.bot_id, message="PogChamp")

        # Store message
        else:
            message_store.store_message(payload.text)


    # Custom redeem event
    @commands.Component.listener()
    async def event_custom_redemption_add(self, payload: twitchio.ChannelPointsRedemptionAdd) -> None:
        print(f"{payload.user.name} redeemed '{payload.reward.title}'!")
        if payload.user_input:
            print(f"They said: {payload.user_input}")
        
        # Auto create commands
        if payload.reward.title == "Créé une commande lybott":
            parts = payload.user_input.split(maxsplit=1)
            if len(parts) < 2:
                response = "Je n'ai pas réussi à ajouter/modifier ta commande lypoppIdk mais un modérateur va s'en charger lypoppYeah"
                await payload.broadcaster.send_message(sender=self.bot.bot_id, message=response)
                return

            name, text = parts
            name = name.lstrip("!").lower()

            cmd = add_dict_command(name, text)
            if cmd == None:
                response = f"Cette commande existe déjà, demande à un modo pour en créer une autre !"
            else:
                response = f"Commande !{name} ajoutée !"
                self.bot.add_command(cmd)
            
            await payload.broadcaster.send_message(sender=self.bot.bot_id, message=response)

        # Auto vip someone
        if payload.reward.title == "VIP":
            await payload.broadcaster.add_vip(payload.user)

        # Troll first
        if payload.reward.title == "First":
            response = f"Erm Ackshuallay c'était moi le first "
            await payload.broadcaster.send_message(sender=self.bot.bot_id, message=response)


    # Follow event
    @commands.Component.listener()
    async def event_follow(self, payload: twitchio.ChannelFollow) -> None:
        response = f"Merci beaucoup pour le follow {payload.user.display_name} <3"
        await payload.broadcaster.send_message(sender=self.bot.bot_id, message=response)


    # Follow event
    @commands.Component.listener()
    async def event_raid(self, payload: twitchio.ChannelRaid) -> None:
        response = f"lypoppLook Cachez vous, {payload.viewer_count} bokoblins nous attaque !!!"
        await payload.to_broadcaster.send_message(sender=self.bot.bot_id, message=response)
        await payload.to_broadcaster.send_shoutout(payload.from_broadcaster, self.bot.bot_id)


    # Stream started event
    @commands.Component.listener()
    async def event_stream_online(self, payload: twitchio.StreamOnline) -> None:
        LOGGER.info("Stream Started.")
        response = "YOOOOOOOOOOOOOOOOOO"
        await payload.broadcaster.send_message(sender=self.bot.bot_id, message=response)


    # Stream ended event
    @commands.Component.listener()
    async def event_stream_offline(self, payload: twitchio.StreamOffline) -> None:
        lurk_manager.stop_all_lurks()
        LOGGER.info("Stream ended — all active lurks stopped.")


    # ---------------------------------------------------- #
    # --------------------- COMMANDS --------------------- #
    # ---------------------------------------------------- #

    # Reply command
    @commands.command()
    async def reply(self, ctx: commands.Context, *, message: str) -> None:
        """!reply <message>"""
        if message:
            await ctx.reply(message)


    # Quote command
    @commands.command()
    async def quote(self, ctx: commands.Context) -> None:
        """!quote - renvoie un message aléatoire déjà dit dans le chat"""
        text = message_store.get_random_message()
        if text is None:
            await ctx.reply("Aucun message enregistré pour l'instant.")
            return

        await ctx.reply(text)

    @commands.command()
    async def followage(self, ctx: commands.Context, *, message: str) -> None:
        """!followage (<user>) - donne la duréée de follow de la personne"""
        follow_info : twitchio.ChannelFollowerEvent | None = ctx.author.follow_info()
        user_name = ctx.author.display_name
        match follow_info:
            case None :
                await ctx.reply(f"{user_name} ne follow pas la chaine ;(")
            case _:
                time_diff = datetime.now() - follow_info.followed_at
                await ctx.reply(f"{user_name} follow la chaine depuis {time_diff.days} jours !")

    # AddCmd command
    @commands.is_moderator()
    @commands.command(name="addcmd")
    async def add_cmd(self, ctx: commands.Context, *, message: str) -> None:
        """!addcmd <nom> <texte>"""
        parts = message.split(maxsplit=1)
        if len(parts) < 2:
            await ctx.reply("Usage: !addcmd <nom> <texte>")
            return

        name, text = parts
        name = name.lstrip("!").lower()

        cmd = add_dict_command(name, text)
        if cmd == None:
            response = f"Cette commande existe déjà, demande à un modo pour en créer une autre !"
        else:
            response = f"Commande !{name} ajoutée !"
            self.bot.add_command(cmd)

        await ctx.reply(response)


    # Start lurk command
    @commands.command()
    async def lurk(self, ctx: commands.Context) -> None:
        """!lurk - enter lurk mode (stream must be live)"""
        stream = await ctx.broadcaster.fetch_stream()
        if stream is None:
            await ctx.reply("Le stream n'est pas en cours, pas besoin de lurk !")
            return

        lurk_manager.start_lurk(ctx.chatter.id)
        await ctx.reply(f"Merci pour le lurk {ctx.chatter.display_name} !")


    # See lurk time command
    @commands.command()
    async def lurktime(self, ctx: commands.Context) -> None:
        """!lurktime - check your total lurk time"""
        total = lurk_manager.lurk_totals.get(ctx.chatter.id, 0)
        await ctx.reply(f"{ctx.chatter.display_name}, ton total de lurk est de {lurk_manager.format_duration(total)} !")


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
    finally:
        lurk_manager.stop_all_lurks()

if __name__ == "__main__":
    main()
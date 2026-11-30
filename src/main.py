import asyncio
import logging
import twitchio
from LurkTracker import lurk_manager
from Bot.bot import Bot

MAIN_LOGGER: logging.Logger = logging.getLogger("Main")

def main() -> None:
    # Setup logging, this is optional, however a nice to have...
    twitchio.utils.setup_logging(level=logging.INFO)

    async def runner() -> None:
        async with Bot() as bot:
            await bot.start()

    try:
        asyncio.run(runner())
    except KeyboardInterrupt:
        MAIN_LOGGER.warning("Shutting down due to Keyboard Interrupt...")
    finally:
        lurk_manager.stop_all_lurks()

if __name__ == "__main__":
    main()
import asyncio
import logging

from core.bot import bot
from core.assistant import call_py, start_assistant
from core.calls import register_stream_end

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


async def main() -> None:
    print("🚀 Starting Homies Music Bot…")

    await bot.start()
    await start_assistant()
    await call_py.start()
    register_stream_end()

    print("✅ Bot, assistant, and PyTgCalls are running.")
    print("   Send /start in Telegram to begin.")

    await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Shutting down…")

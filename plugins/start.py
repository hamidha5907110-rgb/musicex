from pyrogram import Client, filters
from pyrogram.types import CallbackQuery

from core.keyboards import main_menu
from core.database import add_user


HELP_TEXT = (
    "**🎶 Homies Music Bot — Help**\n\n"
    "**Group commands**\n"
    "• `/play <song>` — search & queue\n"
    "• `/skip` — skip current track\n"
    "• `/pause` / `/resume` — control playback\n"
    "• `/stop` — stop & clear queue\n"
    "• `/queue` — show queue\n"
    "• `/admin` — admin panel\n\n"
    "**Anywhere**\n"
    "• `/search <song>` — preview a track\n\n"
    "**Owner (private)**\n"
    "• `/owner` — owner panel\n"
    "• `/broadcast <text>` — announce to all groups\n"
    "• `/stats` — bot statistics"
)


@Client.on_message(filters.command("start"))
async def start(_, message):
    await add_user(message.from_user.id)
    await message.reply_text(
        "**🎶 Welcome to Homies Music Bot**\n\n"
        "Add me to a group, start a voice chat, and send "
        "`/play <song>` — I'll handle the rest.\n\n"
        "Use the buttons below to explore.",
        reply_markup=main_menu(),
    )


@Client.on_message(filters.command("help"))
async def help_cmd(_, message):
    await message.reply_text(HELP_TEXT, reply_markup=main_menu())


@Client.on_callback_query(filters.regex("^menu_"))
async def menu_cb(_, cb: CallbackQuery):
    data = cb.data
    alerts = {
        "menu_play": "Send `/play song name` in a group 😉",
        "menu_search": "Send `/search song name` to preview a track 🔍",
        "menu_queue": "Send `/queue` in a group to see the current queue 📋",
        "menu_settings": "Send `/admin` in a group or `/owner` in private 👑",
    }
    msg = alerts.get(data)
    if msg:
        await cb.answer(msg, show_alert=True)
    else:
        await cb.answer()

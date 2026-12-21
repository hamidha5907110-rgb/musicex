import uuid

from pyrogram import Client, filters
from pyrogram.enums import ChatType
from pyrogram.types import CallbackQuery

from core.calls import enqueue, play_next, current_track
from core.database import get_setting
from core.keyboards import search_result_buttons
from core.youtube import search_song

SEARCH_CACHE: dict[str, object] = {}


@Client.on_message(filters.command("search"))
async def search_cmd(_, message):
    if await get_setting("maintenance", False):
        return await message.reply("🚫 **Bot is under maintenance.**")

    query = " ".join(message.command[1:]).strip()
    if not query:
        return await message.reply("**Usage:** `/search <song name>`")

    status = await message.reply("🔎 **Searching…**")

    try:
        track = search_song(query, message.from_user.mention)
    except Exception as e:
        return await status.edit_text(f"❌ **Search failed.**\n`{e}`")

    tid = str(uuid.uuid4())[:8]
    SEARCH_CACHE[tid] = track

    caption = (
        f"**🔍 Search Result**\n\n"
        f"**🎵 Title:** {track.title}\n"
        f"**⏱ Duration:** {track.duration}"
    )
    buttons = search_result_buttons(tid)

    if track.thumbnail:
        await status.delete()
        await message.reply_photo(
            photo=track.thumbnail,
            caption=caption,
            reply_markup=buttons,
        )
    else:
        await status.edit_text(caption, reply_markup=buttons)


@Client.on_callback_query(filters.regex("^playsrc:"))
async def playsrc_cb(_, cb: CallbackQuery):
    tid = cb.data.split(":", 1)[1]
    track = SEARCH_CACHE.get(tid)
    if not track:
        return await cb.answer("⏰ Search result expired", show_alert=True)

    if cb.message.chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        return await cb.answer("💡 Use `/play` inside a group!", show_alert=True)

    chat_id = cb.message.chat.id
    await enqueue(chat_id, track)

    if current_track(chat_id) is None:
        await play_next(chat_id)
        await cb.answer("▶️ Playing now!", show_alert=False)
    else:
        await cb.answer("➕ Added to queue", show_alert=False)


@Client.on_callback_query(filters.regex("^queuesrc:"))
async def queuesrc_cb(_, cb: CallbackQuery):
    tid = cb.data.split(":", 1)[1]
    track = SEARCH_CACHE.get(tid)
    if not track:
        return await cb.answer("⏰ Search result expired", show_alert=True)

    if cb.message.chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        return await cb.answer("💡 Use `/play` inside a group!", show_alert=True)

    pos = await enqueue(cb.message.chat.id, track)
    await cb.answer(f"➕ Queued at #{pos}", show_alert=False)

from pyrogram import Client, filters
from pyrogram.enums import ChatMemberStatus, ChatType
from pyrogram.types import CallbackQuery

from core.assistant import call_py
from core.calls import (
    enqueue,
    play_next,
    current_track,
    queue_list,
    clear_queue,
    queues,
)
from core.database import get_chat, update_chat, get_setting
from core.youtube import search_song


async def _is_admin(client, chat_id: int, user_id: int) -> bool:
    try:
        member = await client.get_chat_member(chat_id, user_id)
        return member.status in (
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.CREATOR,
        )
    except Exception:
        return False


@Client.on_message(filters.command(["play", "song"]) & filters.group)
async def play_cmd(_, message):
    if await get_setting("maintenance", False):
        return await message.reply("🚫 **Bot is under maintenance.**")

    query = " ".join(message.command[1:]).strip()
    if not query:
        return await message.reply(
            "**Usage:** `/play <song name or YouTube URL>`"
        )

    status = await message.reply("🔎 **Searching…**")

    try:
        track = search_song(query, message.from_user.mention)
    except Exception as e:
        return await status.edit_text(f"❌ **Search failed.**\n`{e}`")

    position = await enqueue(message.chat.id, track)

    if current_track(message.chat.id) is None:
        await status.delete()
        await play_next(message.chat.id)
    else:
        await status.edit_text(
            f"**➕ Added to Queue**\n\n"
            f"**Title:** {track.title}\n"
            f"**Duration:** {track.duration}\n"
            f"**Position:** #{position}"
        )


@Client.on_message(filters.command("queue") & filters.group)
async def queue_cmd(_, message):
    tracks = queue_list(message.chat.id)
    if not tracks:
        return await message.reply("**📋 Queue is empty.**")
    lines = [f"{i + 1}. {t.title} — {t.duration}" for i, t in enumerate(tracks)]
    await message.reply("**📋 Upcoming Queue**\n\n" + "\n".join(lines))


@Client.on_message(filters.command("skip") & filters.group)
async def skip_cmd(_, message):
    chat_id = message.chat.id
    try:
        await call_py.leave_group_call(chat_id)
    except Exception:
        pass
    track = await play_next(chat_id)
    if track:
        await message.reply(f"⏭ **Skipped to:** {track.title}")
    else:
        await message.reply("⏹ **Queue ended.**")


@Client.on_message(filters.command("pause") & filters.group)
async def pause_cmd(_, message):
    try:
        await call_py.pause_stream(message.chat.id)
        await message.reply("⏸ **Paused.**")
    except Exception:
        await message.reply("⚠️ **Nothing is playing.**")


@Client.on_message(filters.command("resume") & filters.group)
async def resume_cmd(_, message):
    try:
        await call_py.resume_stream(message.chat.id)
        await message.reply("▶️ **Resumed.**")
    except Exception:
        await message.reply("⚠️ **Nothing is paused.**")


@Client.on_message(filters.command("stop") & filters.group)
async def stop_cmd(_, message):
    clear_queue(message.chat.id)
    await update_chat(message.chat.id, loop=False)
    try:
        await call_py.leave_group_call(message.chat.id)
    except Exception:
        pass
    await message.reply("⏹ **Stopped and cleared queue.**")


@Client.on_callback_query(filters.regex("^(pause|resume|skip|stop|loop|queue)$"))
async def playback_cb(_, cb: CallbackQuery):
    chat_id = cb.message.chat.id
    data = cb.data

    if data == "pause":
        try:
            await call_py.pause_stream(chat_id)
            await cb.answer("⏸ Paused")
        except Exception:
            await cb.answer("Nothing is playing", show_alert=True)

    elif data == "resume":
        try:
            await call_py.resume_stream(chat_id)
            await cb.answer("▶️ Resumed")
        except Exception:
            await cb.answer("Nothing is paused", show_alert=True)

    elif data == "skip":
        try:
            await call_py.leave_group_call(chat_id)
        except Exception:
            pass
        track = await play_next(chat_id)
        await cb.answer(
            f"⏭ Skipped → {track.title[:40]}" if track else "Queue ended",
            show_alert=False,
        )

    elif data == "stop":
        clear_queue(chat_id)
        await update_chat(chat_id, loop=False)
        try:
            await call_py.leave_group_call(chat_id)
        except Exception:
            pass
        await cb.answer("⏹ Stopped", show_alert=True)

    elif data == "loop":
        doc = await get_chat(chat_id)
        current = doc.get("loop", False)
        await update_chat(chat_id, loop=not current)
        await cb.answer(
            "🔁 Loop ON" if not current else "🔁 Loop OFF",
            show_alert=False,
        )

    elif data == "queue":
        tracks = queue_list(chat_id)
        if not tracks:
            await cb.answer("Queue is empty 📋", show_alert=True)
        else:
            text = "\n".join(
                f"{i + 1}. {t.title} — {t.duration}"
                for i, t in enumerate(tracks[:15])
            )
            await cb.message.reply(f"**📋 Queue**\n\n{text}")
            await cb.answer()

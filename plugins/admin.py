from pyrogram import Client, filters
from pyrogram.enums import ChatMemberStatus
from pyrogram.types import CallbackQuery

from core.assistant import call_py
from core.calls import clear_queue
from core.database import get_chat, update_chat
from core.keyboards import admin_panel
from config import DEFAULT_VOLUME


async def _is_admin(client, chat_id: int, user_id: int) -> bool:
    try:
        member = await client.get_chat_member(chat_id, user_id)
        return member.status in (
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.CREATOR,
        )
    except Exception:
        return False


@Client.on_message(filters.command("admin") & filters.group)
async def admin_cmd(_, message):
    if not await _is_admin(_, message.chat.id, message.from_user.id):
        return await message.reply("⛔ **Admins only.**")
    await message.reply_text(
        "**⚙️ Admin Panel**\n\n"
        "Control volume, loop mode, and the queue for this group.",
        reply_markup=admin_panel(),
    )


@Client.on_callback_query(
    filters.regex("^(vol_up|vol_down|toggle_loop|clear_queue)$")
)
async def admin_cb(_, cb: CallbackQuery):
    chat_id = cb.message.chat.id

    if not await _is_admin(_, chat_id, cb.from_user.id):
        return await cb.answer("⛔ Admins only.", show_alert=True)

    doc = await get_chat(chat_id)
    volume = doc.get("volume", DEFAULT_VOLUME)
    data = cb.data

    if data == "vol_up":
        volume = min(volume + 10, 200)
        await update_chat(chat_id, volume=volume)
        try:
            await call_py.change_volume_call(chat_id, volume)
        except Exception:
            pass
        await cb.answer(f"🔊 Volume: {volume}%")

    elif data == "vol_down":
        volume = max(volume - 10, 1)
        await update_chat(chat_id, volume=volume)
        try:
            await call_py.change_volume_call(chat_id, volume)
        except Exception:
            pass
        await cb.answer(f"🔉 Volume: {volume}%")

    elif data == "toggle_loop":
        current = doc.get("loop", False)
        await update_chat(chat_id, loop=not current)
        await cb.answer(
            "🔁 Loop ON" if not current else "🔁 Loop OFF"
        )

    elif data == "clear_queue":
        clear_queue(chat_id)
        await cb.answer("🗑 Queue cleared", show_alert=True)

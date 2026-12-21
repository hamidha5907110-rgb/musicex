from pyrogram import Client, filters
from pyrogram.enums import ChatType
from pyrogram.types import CallbackQuery

from core.database import (
    get_setting,
    set_setting,
    count_users,
    count_chats,
)
from core.keyboards import owner_panel
from core.calls import now_playing
from config import OWNER_ID


@Client.on_message(filters.command("owner") & filters.user(OWNER_ID))
async def owner_cmd(_, message):
    await message.reply_text(
        "**👑 Owner Panel**\n\n"
        "System-wide controls for Homies Music Bot.",
        reply_markup=owner_panel(),
    )


@Client.on_message(filters.command("stats") & filters.user(OWNER_ID))
async def stats_cmd(_, message):
    users = await count_users()
    chats = await count_chats()
    playing = len(now_playing)
    maint = await get_setting("maintenance", False)
    await message.reply(
        f"**📊 Homies Music Bot Stats**\n\n"
        f"**Users:** {users}\n"
        f"**Groups:** {chats}\n"
        f"**Active streams:** {playing}\n"
        f"**Maintenance:** {'ON' if maint else 'OFF'}"
    )


@Client.on_callback_query(filters.regex("^owner_"))
async def owner_cb(_, cb: CallbackQuery):
    if cb.from_user.id != OWNER_ID:
        return await cb.answer("👑 Owner only.", show_alert=True)

    data = cb.data

    if data == "owner_broadcast":
        await cb.answer(
            "Send `/broadcast <message>` to notify all groups.",
            show_alert=True,
        )

    elif data == "owner_stats":
        users = await count_users()
        chats = await count_chats()
        maint = await get_setting("maintenance", False)
        await cb.answer(
            f"👥 {users} users · 💬 {chats} groups · "
            f"🚫 Maint: {'ON' if maint else 'OFF'}",
            show_alert=True,
        )

    elif data == "owner_maint":
        current = await get_setting("maintenance", False)
        await set_setting("maintenance", not current)
        await cb.answer(
            f"🚫 Maintenance {'enabled' if not current else 'disabled'}",
            show_alert=True,
        )


@Client.on_message(filters.command("broadcast") & filters.user(OWNER_ID))
async def broadcast_cmd(_, message):
    text = " ".join(message.command[1:]).strip()
    if not text:
        return await message.reply("**Usage:** `/broadcast <message>`")

    sent = 0
    failed = 0
    async for dialog in _.get_dialogs(limit=200):
        if dialog.chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
            try:
                await _.send_message(dialog.chat.id, text)
                sent += 1
            except Exception:
                failed += 1
    await message.reply(f"✅ **Sent:** {sent} · ❌ **Failed:** {failed}")

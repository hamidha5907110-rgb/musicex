from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from config import SUPPORT_CHANNEL


def _btn(text: str, style: str = None, **kwargs) -> InlineKeyboardButton:
    """Apply Bot API 9.4 button style when available, otherwise plain."""
    if style is not None:
        try:
            return InlineKeyboardButton(text, style=style, **kwargs)
        except TypeError:
            pass
    return InlineKeyboardButton(text, **kwargs)


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            _btn("🎵 Play a Song", style="success", callback_data="menu_play"),
            _btn("🔍 Search", style="primary", callback_data="menu_search"),
        ],
        [
            _btn("📋 Queue", style="primary", callback_data="menu_queue"),
            _btn("⚙️ Settings", style="primary", callback_data="menu_settings"),
        ],
        [
            _btn("📢 Support Channel", style="success", url=SUPPORT_CHANNEL),
        ],
    ])


def now_playing_card(queue_len: int = 0) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            _btn("▶️ Resume", style="success", callback_data="resume"),
            _btn("⏸ Pause", style="primary", callback_data="pause"),
            _btn("⏭ Skip", style="primary", callback_data="skip"),
        ],
        [
            _btn("⏹ Stop", style="danger", callback_data="stop"),
            _btn("🔁 Loop", style="primary", callback_data="loop"),
            _btn(f"📋 Queue ({queue_len})", style="primary", callback_data="queue"),
        ],
        [
            _btn("📢 Support Channel", style="success", url=SUPPORT_CHANNEL),
        ],
    ])


def admin_panel() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            _btn("🔊 Volume +", style="success", callback_data="vol_up"),
            _btn("🔉 Volume −", style="primary", callback_data="vol_down"),
        ],
        [
            _btn("🔁 Toggle Loop", style="primary", callback_data="toggle_loop"),
            _btn("🗑 Clear Queue", style="danger", callback_data="clear_queue"),
        ],
        [
            _btn("📢 Support", style="success", url=SUPPORT_CHANNEL),
        ],
    ])


def owner_panel() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            _btn("📢 Broadcast", style="success", callback_data="owner_broadcast"),
            _btn("📊 Stats", style="primary", callback_data="owner_stats"),
        ],
        [
            _btn("🚫 Maintenance", style="danger", callback_data="owner_maint"),
            _btn("📢 Support", style="success", url=SUPPORT_CHANNEL),
        ],
    ])


def search_result_buttons(track_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            _btn("▶️ Play Now", style="success", callback_data=f"playsrc:{track_id}"),
            _btn("📋 Queue", style="primary", callback_data=f"queuesrc:{track_id}"),
        ],
        [
            _btn("📢 Support Channel", style="success", url=SUPPORT_CHANNEL),
        ],
    ])

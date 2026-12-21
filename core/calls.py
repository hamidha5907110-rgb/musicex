import logging
from collections import defaultdict, deque
from typing import Dict, Deque

from pytgcalls import filters as flt
from pytgcalls.types import MediaStream, StreamEnded

from core.assistant import call_py, assistant_username
from core.bot import bot
from core.database import get_chat
from core.keyboards import now_playing_card
from core.youtube import Track, search_song

queues: Dict[int, Deque[Track]] = defaultdict(deque)
now_playing: Dict[int, Track] = {}

_registered = False


async def enqueue(chat_id: int, track: Track) -> int:
    queues[chat_id].append(track)
    return len(queues[chat_id])


def current_track(chat_id: int):
    return now_playing.get(chat_id)


def queue_list(chat_id: int):
    return list(queues[chat_id])


def clear_queue(chat_id: int) -> None:
    queues[chat_id].clear()
    now_playing.pop(chat_id, None)


async def _notify_now_playing(chat_id: int, track: Track, remaining: int):
    caption = (
        f"**▶️ Now Playing**\n\n"
        f"**🎵 Title:** {track.title}\n"
        f"**⏱ Duration:** {track.duration}\n"
        f"**👤 Requested by:** {track.requester}"
    )
    buttons = now_playing_card(remaining)
    if track.thumbnail:
        try:
            await bot.send_photo(
                chat_id,
                photo=track.thumbnail,
                caption=caption,
                reply_markup=buttons,
            )
            return
        except Exception:
            pass
    try:
        await bot.send_message(chat_id, caption, reply_markup=buttons)
    except Exception as e:
        logging.error(f"Notify failed: {e}")


async def play_next(chat_id: int) -> Track | None:
    if not queues[chat_id]:
        now_playing.pop(chat_id, None)
        try:
            await call_py.leave_group_call(chat_id)
        except Exception:
            pass
        return None

    track = queues[chat_id].popleft()
    now_playing[chat_id] = track

    try:
        await call_py.play(chat_id, MediaStream(track.stream_url))
    except Exception as e:
        logging.error(f"First play attempt failed: {e}")
        played = False
        if track.webpage_url:
            try:
                fresh = search_song(track.webpage_url, track.requester)
                await call_py.play(chat_id, MediaStream(fresh.stream_url))
                track = fresh
                now_playing[chat_id] = fresh
                played = True
            except Exception as e2:
                logging.error(f"Retry failed: {e2}")
        if not played:
            now_playing.pop(chat_id, None)
            hint = (
                f"⚠️ **Could not play** `{track.title}`\n\n"
                f"**Reason:** `{str(e)[:120]}`\n"
            )
            if assistant_username:
                hint += (
                    f"\n💡 Make sure **@{assistant_username}** is a member "
                    f"of this group, and a voice chat is active."
                )
            try:
                await bot.send_message(chat_id, hint)
            except Exception:
                pass
            return None

    await _notify_now_playing(chat_id, track, len(queues[chat_id]))
    return track


def register_stream_end() -> None:
    """Idempotent stream-end handler registration."""
    global _registered
    if _registered:
        return
    _registered = True

    @call_py.on_update(flt.stream_end())
    async def _on_stream_end(_, update: StreamEnded):
        chat_id = update.chat_id
        try:
            doc = await get_chat(chat_id)
            if doc.get("loop") and now_playing.get(chat_id):
                queues[chat_id].appendleft(now_playing[chat_id])
            await play_next(chat_id)
        except Exception as e:
            logging.error(f"Stream end handler failed: {e}")

import yt_dlp
from dataclasses import dataclass
from typing import Optional

YDL_OPTS = {
    "format": "bestaudio/best",
    "quiet": True,
    "no_warnings": True,
    "noplaylist": True,
    "extract_flat": False,
    "default_search": "ytsearch1",
    "source_address": "0.0.0.0",
}


@dataclass
class Track:
    title: str
    duration: str
    duration_seconds: int
    thumbnail: str
    stream_url: str
    requester: str
    webpage_url: str = ""


def _fmt_duration(seconds: Optional[int]) -> str:
    if not seconds:
        return "Live / Unknown"
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def search_song(query: str, requester: str) -> Track:
    with yt_dlp.YoutubeDL(YDL_OPTS) as ydl:
        info = ydl.extract_info(query, download=False)
        if "entries" in info:
            info = info["entries"][0]
        return Track(
            title=info.get("title", "Unknown Title"),
            duration=_fmt_duration(info.get("duration")),
            duration_seconds=int(info.get("duration") or 0),
            thumbnail=info.get("thumbnail", ""),
            stream_url=info.get("url") or info.get("webpage_url", ""),
            requester=requester,
            webpage_url=info.get("webpage_url", ""),
        )

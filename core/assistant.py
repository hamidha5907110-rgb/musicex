from pyrogram import Client
from pytgcalls import PyTgCalls
from config import API_ID, API_HASH, SESSION_STRING

assistant = Client(
    "homies_assistant",
    api_id=API_ID,
    api_hash=API_HASH,
    session_string=SESSION_STRING,
)

call_py = PyTgCalls(assistant)

assistant_username: str = ""


async def start_assistant() -> None:
    global assistant_username
    await assistant.start()
    me = await assistant.get_me()
    assistant_username = me.username or ""

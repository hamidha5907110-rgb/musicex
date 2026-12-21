from motor.motor_asyncio import AsyncIOMotorClient
from config import MONGO_URL, DATABASE_NAME

client = AsyncIOMotorClient(MONGO_URL)
db = client[DATABASE_NAME]

chats = db["chats"]
settings = db["settings"]
users = db["users"]


async def get_chat(chat_id: int) -> dict:
    doc = await chats.find_one({"_id": chat_id})
    return doc or {}


async def update_chat(chat_id: int, **fields) -> None:
    await chats.update_one({"_id": chat_id}, {"$set": fields}, upsert=True)


async def get_setting(key: str, default=None):
    doc = await settings.find_one({"_id": key})
    return doc["value"] if doc else default


async def set_setting(key: str, value) -> None:
    await settings.update_one(
        {"_id": key}, {"$set": {"value": value}}, upsert=True
    )


async def add_user(user_id: int) -> None:
    await users.update_one(
        {"_id": user_id},
        {"$setOnInsert": {"user_id": user_id}},
        upsert=True,
    )


async def count_users() -> int:
    return await users.count_documents({})

async def count_chats() -> int:
    return await chats.count_documents({})

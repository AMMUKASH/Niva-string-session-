from motor.motor_asyncio import AsyncIOMotorClient
from config import MONGO_URL

client = AsyncIOMotorClient(MONGO_URL)
db = client["nova_session_bot"]
users_col = db["users"]

async def add_user(user_id: int, username: str | None = None):
    await users_col.update_one(
        {"_id": user_id},
        {"$set": {"username": username or ""}},
        upsert=True,
    )

async def get_all_users() -> list[int]:
    cursor = users_col.find({}, {"_id": 1})
    return [doc["_id"] async for doc in cursor]

async def total_users() -> int:
    return await users_col.count_documents({})

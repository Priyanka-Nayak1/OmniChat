import asyncio
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from config.settings import settings

_clients: dict[asyncio.AbstractEventLoop, AsyncIOMotorClient] = {}


def get_client() -> AsyncIOMotorClient:
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

    global _clients
    if loop not in _clients:
        print(f"[MongoDB] Initializing client for event loop: {id(loop)}")
        _clients[loop] = AsyncIOMotorClient(
            settings.mongodb_uri,
            serverSelectionTimeoutMS=5000,
        )
    return _clients[loop]


def get_database() -> AsyncIOMotorDatabase:
    return get_client()[settings.mongodb_db]


async def connect_db() -> None:
    # Pre-initialize client for the startup event loop
    get_client()


async def ping_db() -> None:
    """Verify MongoDB is reachable; raises with a clear message if not."""
    client = get_client()
    try:
        await client.admin.command("ping")
    except Exception as e:
        raise ConnectionError(
            "Cannot connect to MongoDB at "
            f"{settings.mongodb_uri}. "
            "Start MongoDB locally (e.g. run `mongod`) or update MONGODB_URI in backend/.env. "
            f"Details: {e}"
        ) from e


async def close_db() -> None:
    global _clients
    for client in list(_clients.values()):
        client.close()
    _clients.clear()

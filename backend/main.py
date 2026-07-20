import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.settings import settings
from controllers.auth_controller import router as auth_router
from controllers.chat_controller import router as chat_router
from controllers.conversation_controller import router as conversation_router
from controllers.upload_controller import router as upload_router
from db import close_db, connect_db, ensure_indexes, ping_db

os.makedirs("uploads", exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    try:
        await ping_db()
        await ensure_indexes()
    except ConnectionError as e:
        print(f"\n[MongoDB] {e}\n")
        raise
    yield
    await close_db()


from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Multimodal RAG API", lifespan=lifespan)

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.include_router(auth_router)
app.include_router(conversation_router)
app.include_router(upload_router)
app.include_router(chat_router)


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

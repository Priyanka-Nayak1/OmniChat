import asyncio
import os
import sys
import json

backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", "Documents", "projects", "personalProj", "multimodal_app", "backend"))
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)
    
from dotenv import load_dotenv
load_dotenv(dotenv_path=os.path.join(backend_path, ".env"))

from db.client import get_database

async def main():
    db = get_database()
    cursor = db.conversations.find({"file_type": "video"})
    docs = await cursor.to_list(length=100)
    
    with open("all_videos_output.txt", "w", encoding="utf-8") as f:
        for doc in docs:
            f.write(f"Session ID: {doc['_id']}\n")
            f.write(f"  Title: {doc.get('title')}\n")
            f.write(f"  Status: {doc.get('upload_status')}\n")
            f.write(f"  Has Summary: {doc.get('video_summary') is not None}\n")
            f.write(f"  Has Timestamps: {doc.get('video_timestamps') is not None}\n")
            f.write(f"  Has Diarization: {doc.get('video_diarization') is not None}\n")
            if doc.get("video_diarization"):
                f.write(f"  Diarization Count: {len(doc['video_diarization'])}\n")
            f.write("-" * 40 + "\n")
    print("Done! Output written to backend/all_videos_output.txt")

if __name__ == "__main__":
    asyncio.run(main())

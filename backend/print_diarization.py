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
from bson import ObjectId

async def main():
    db = get_database()
    doc = await db.conversations.find_one({"_id": ObjectId("6a31298c25046c1ee7786bfd")})
    if not doc:
        print("Document not found.")
        return
    
    with open("diarization_output.txt", "w", encoding="utf-8") as f:
        f.write(f"Status: {doc.get('upload_status')}\n")
        f.write(f"Summary: {doc.get('video_summary')}\n")
        f.write(f"Timestamps: {json.dumps(doc.get('video_timestamps'), indent=2, ensure_ascii=False)}\n")
        f.write(f"Diarization: {json.dumps(doc.get('video_diarization'), indent=2, ensure_ascii=False)}\n")
    print("Diarization output written to backend/diarization_output.txt")

if __name__ == "__main__":
    asyncio.run(main())

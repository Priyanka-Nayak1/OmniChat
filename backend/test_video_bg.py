import asyncio
import os
import sys

backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", "Documents", "projects", "personalProj", "multimodal_app", "backend"))
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)
    
from dotenv import load_dotenv
load_dotenv(dotenv_path=os.path.join(backend_path, ".env"))

from db.client import get_database
from bson import ObjectId
from repositories.conversation_repository import ConversationRepository
import traceback

async def simulate_background_processing(user_id: str, session_id: str, file_path: str):
    db = get_database()
    doc = await db.conversations.find_one({"_id": ObjectId(session_id)})
    if not doc:
        print("Document not found.")
        return
        
    summary = doc.get("video_summary")
    timestamps = doc.get("video_timestamps")
    diarization = doc.get("video_diarization")
    
    print("Retrieved video analysis from DB:")
    print("Summary is present:", summary is not None)
    print(f"Timestamps: {len(timestamps)} items" if timestamps else "None")
    print(f"Diarization: {len(diarization)} items" if diarization else "None")
    
    try:
        print("Indexing transcript in Chroma...")
        full_transcript = " ".join([f"{d.get('speaker', 'Speaker')}: {d.get('text', '')}" for d in diarization])
        if full_transcript.strip():
            from langchain_core.documents import Document
            from langchain_text_splitters import RecursiveCharacterTextSplitter
            from rag import get_vectorstore

            doc_obj = Document(
                page_content=full_transcript,
                metadata={"source": file_path, "type": "video_transcript"},
            )
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
            splits = text_splitter.split_documents([doc_obj])
            print(f"Splits count: {len(splits)}")

            vectorstore = get_vectorstore(user_id, session_id)
            vectorstore.add_documents(documents=splits)
            print("Chroma indexing succeeded!")
            
            print("Updating upload status to 'ready'...")
            await ConversationRepository.set_upload_status(session_id, user_id, "ready")
            print("Updated successfully!")
    except Exception as e:
        print(f"Failed to process in background: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    user_id = "6a1e869cdbe4b72ec882721e"
    session_id = "6a31298c25046c1ee7786bfd"
    file_path = os.path.join(backend_path, "uploads", user_id, session_id, "videoplayback.mp4")
    asyncio.run(simulate_background_processing(user_id, session_id, file_path))

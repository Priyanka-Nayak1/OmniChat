import os

from fastapi import HTTPException, UploadFile, status, BackgroundTasks

from models.upload import UploadResponse
from repositories.conversation_repository import ConversationRepository
from services.rag_service import RagService


class UploadService:
    @staticmethod
    def _safe_filename(filename: str) -> str:
        return os.path.basename(filename).replace("..", "").strip() or "upload"

    @staticmethod
    async def _run_background_processing(
        user_id: str,
        session_id: str,
        file_path: str,
        file_type: str,
    ) -> None:
        try:
            import asyncio
            loop = asyncio.get_event_loop()
            if file_type == "video":
                from rag import process_video
                summary, timestamps, diarization = await loop.run_in_executor(
                    None, process_video, file_path
                )
                await ConversationRepository.update_video_analysis(
                    session_id=session_id,
                    user_id=user_id,
                    summary=summary,
                    timestamps=timestamps,
                    diarization=diarization,
                )

                # Index transcript in Chroma
                full_transcript = " ".join([f"{d.get('speaker', 'Speaker')}: {d.get('text', '')}" for d in diarization])
                if full_transcript.strip():
                    from langchain_core.documents import Document
                    from langchain_text_splitters import RecursiveCharacterTextSplitter
                    from rag import get_vectorstore

                    doc = Document(
                        page_content=full_transcript,
                        metadata={"source": file_path, "type": "video_transcript"},
                    )
                    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
                    splits = text_splitter.split_documents([doc])

                    def index_task():
                        vectorstore = get_vectorstore(user_id, session_id)
                        vectorstore.add_documents(documents=splits)

                    await loop.run_in_executor(None, index_task)
            else:
                await loop.run_in_executor(
                    None, RagService.save_and_process, user_id, session_id, file_path, file_type
                )
                await ConversationRepository.set_upload_status(session_id, user_id, "ready")
        except Exception as e:
            print(f"Background processing error: {e}")
            await ConversationRepository.set_upload_status(session_id, user_id, "failed")

    @staticmethod
    async def handle_upload(
        user_id: str,
        file: UploadFile,
        file_type: str,
        background_tasks: BackgroundTasks = None,
    ) -> UploadResponse:
        if not file.filename:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Filename is required")

        safe_name = UploadService._safe_filename(file.filename)
        conv = await ConversationRepository.create(
            user_id=user_id,
            title=safe_name,
            file_type=file_type,
            filename=safe_name,
        )
        session_id = conv["id"]

        try:
            upload_dir = RagService.upload_dir(user_id, session_id)
            file_path = os.path.join(upload_dir, safe_name)
            content = await file.read()
            with open(file_path, "wb") as f:
                f.write(content)

            if file_type == "video" and background_tasks:
                background_tasks.add_task(
                    UploadService._run_background_processing,
                    user_id,
                    session_id,
                    file_path,
                    file_type,
                )
                return UploadResponse(
                    session_id=session_id,
                    filename=safe_name,
                    file_type=file_type,
                    message="Video file uploaded successfully. Processing started in the background.",
                )
            else:
                RagService.save_and_process(user_id, session_id, file_path, file_type)
                await ConversationRepository.set_upload_status(session_id, user_id, "ready")
                return UploadResponse(
                    session_id=session_id,
                    filename=safe_name,
                    file_type=file_type,
                    message="File processed successfully and added to knowledge base.",
                )
        except Exception as e:
            await ConversationRepository.set_upload_status(session_id, user_id, "failed")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)) from e

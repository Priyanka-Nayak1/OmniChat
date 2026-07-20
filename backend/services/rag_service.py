import os
import shutil

from rag import ask_question, process_audio, process_image, process_pdf, process_video


class RagService:
    @staticmethod
    def upload_dir(user_id: str, session_id: str) -> str:
        path = os.path.join("uploads", user_id, session_id)
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def save_and_process(
        user_id: str,
        session_id: str,
        file_path: str,
        file_type: str,
    ) -> None:
        if file_type == "image":
            process_image(file_path, user_id, session_id)
        elif file_type == "audio":
            process_audio(file_path, user_id, session_id)
        elif file_type == "video":
            summary, timestamps, diarization = process_video(file_path)
            
            import asyncio
            from repositories.conversation_repository import ConversationRepository
            from langchain_core.documents import Document
            from langchain_text_splitters import RecursiveCharacterTextSplitter
            from rag import get_vectorstore
            
            # Synchronous DB update
            asyncio.run(ConversationRepository.update_video_analysis(
                session_id=session_id,
                user_id=user_id,
                summary=summary,
                timestamps=timestamps,
                diarization=diarization,
            ))
            
            # Synchronous indexing
            full_transcript = " ".join([f"{d.get('speaker', 'Speaker')}: {d.get('text', '')}" for d in diarization])
            if full_transcript.strip():
                doc = Document(
                    page_content=full_transcript,
                    metadata={"source": file_path, "type": "video_transcript"},
                )
                text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
                splits = text_splitter.split_documents([doc])
                vectorstore = get_vectorstore(user_id, session_id)
                vectorstore.add_documents(documents=splits)
        else:
            process_pdf(file_path, user_id, session_id)

    @staticmethod
    def ask(user_id: str, session_id: str, query: str, image_base64: str | None = None) -> str:
        return ask_question(query, user_id, session_id, image_base64)

    @staticmethod
    def delete_session_data(user_id: str, session_id: str) -> None:
        upload_path = os.path.join("uploads", user_id, session_id)
        chroma_path = os.path.join("chroma_db", user_id, session_id)
        if os.path.exists(upload_path):
            shutil.rmtree(upload_path, ignore_errors=True)
        if os.path.exists(chroma_path):
            shutil.rmtree(chroma_path, ignore_errors=True)

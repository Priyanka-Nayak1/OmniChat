import os
import base64
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from langchain_core.documents import Document


def get_vectorstore_path(user_id: str, session_id: str) -> str:
    return os.path.join("./chroma_db", user_id, session_id)


def get_embeddings():
    if not os.getenv("GOOGLE_API_KEY"):
        raise ValueError("GOOGLE_API_KEY is not set. Please add it to the backend/.env file.")
    return GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")


def get_llm():
    if not os.getenv("GOOGLE_API_KEY"):
        raise ValueError("GOOGLE_API_KEY is not set. Please add it to the backend/.env file.")
    return ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.3)


def get_vectorstore(user_id: str, session_id: str):
    path = get_vectorstore_path(user_id, session_id)
    os.makedirs(path, exist_ok=True)
    return Chroma(persist_directory=path, embedding_function=get_embeddings())


def process_pdf(file_path: str, user_id: str, session_id: str):
    loader = PyPDFLoader(file_path)
    docs = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(docs)

    if not splits:
        raise ValueError("Could not extract any text from the PDF. It might be empty or scanned.")

    vectorstore = get_vectorstore(user_id, session_id)
    vectorstore.add_documents(documents=splits)


def perform_ocr(file_path: str) -> str:
    with open(file_path, "rb") as image_file:
        image_data = base64.b64encode(image_file.read()).decode("utf-8")

    llm = get_llm()

    prompt = (
        "Perform OCR on this image. Extract all readable text as accurately as possible. "
        "Maintain original structure/layout where possible. Do not include any intro, explanation, "
        "or conversational filler. Output ONLY the extracted text. If no text is found, return nothing."
    )

    message = HumanMessage(
        content=[
            {"type": "text", "text": prompt},
            {
                "type": "image_url",
                "image_url": f"data:image/jpeg;base64,{image_data}",
            },
        ]
    )

    response = llm.invoke([message])
    return response.content


def process_image(file_path: str, user_id: str, session_id: str):
    extracted_text = perform_ocr(file_path)

    if not extracted_text or not extracted_text.strip():
        raise ValueError("Could not extract any text from the image.")

    doc = Document(page_content=extracted_text, metadata={"source": file_path})

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents([doc])

    vectorstore = get_vectorstore(user_id, session_id)
    vectorstore.add_documents(documents=splits)


def _audio_mime_type(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()
    mime_map = {
        ".wav": "audio/wav",
        ".mp3": "audio/mpeg",
        ".mpeg": "audio/mpeg",
        ".m4a": "audio/mp4",
        ".aac": "audio/aac",
        ".ogg": "audio/ogg",
        ".webm": "audio/webm",
        ".flac": "audio/flac",
    }
    return mime_map.get(ext, "audio/mpeg")


def transcribe_audio(file_path: str) -> str:
    with open(file_path, "rb") as audio_file:
        audio_data = base64.b64encode(audio_file.read()).decode("utf-8")

    llm = get_llm()
    prompt = (
        "Transcribe this audio accurately. Return only the transcript text with punctuation. "
        "Do not add any summary or explanation."
    )
    message = HumanMessage(
        content=[
            {"type": "text", "text": prompt},
            {
                "type": "media",
                "mime_type": _audio_mime_type(file_path),
                "data": audio_data,
            },
        ]
    )
    response = llm.invoke([message])
    return response.content


def process_audio(file_path: str, user_id: str, session_id: str):
    transcript = transcribe_audio(file_path)
    if not transcript or not transcript.strip():
        raise ValueError("Could not transcribe the audio.")

    doc = Document(
        page_content=transcript,
        metadata={"source": file_path, "type": "audio_transcript"},
    )
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents([doc])

    vectorstore = get_vectorstore(user_id, session_id)
    vectorstore.add_documents(documents=splits)


def ask_question(
    query: str,
    user_id: str,
    session_id: str,
    image_base64: str | None = None,
) -> str:
    llm = get_llm()

    if not query.strip() and image_base64:
        query = "Describe this image."

    context_text = ""
    has_context = False
    vectorstore_path = get_vectorstore_path(user_id, session_id)

    if os.path.exists(vectorstore_path):
        try:
            vectorstore = get_vectorstore(user_id, session_id)
            retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
            context_docs = retriever.invoke(query)
            if context_docs:
                context_text = "\n\n".join([doc.page_content for doc in context_docs])
                if context_text.strip():
                    has_context = True
        except Exception as e:
            print(f"Error retrieving from vectorstore: {e}")

    if has_context:
        text_prompt = f"""You are a helpful assistant for a RAG (Retrieval-Augmented Generation) application.
Answer the user's question based on the retrieved context below. If the context does not contain the answer, you may answer using your general knowledge or the attached image (if any), but clearly indicate if you are doing so.

### Retrieved Context:
{context_text}

### User Question:
{query}
"""
    else:
        if image_base64:
            text_prompt = f"""You are a helpful assistant. Answer the user's question based on the attached image.

### User Question:
{query}
"""
        else:
            text_prompt = f"""You are a helpful assistant. Answer the user's question directly.

### User Question:
{query}
"""

    messages = []
    if image_base64:
        messages.append(
            HumanMessage(
                content=[
                    {"type": "text", "text": text_prompt},
                    {
                        "type": "image_url",
                        "image_url": image_base64
                        if image_base64.startswith("data:")
                        else f"data:image/jpeg;base64,{image_base64}",
                    },
                ]
            )
        )
    else:
        messages.append(HumanMessage(content=text_prompt))

    response = llm.invoke(messages)
    return response.content


import google.genai as genai
from google.genai import types
from pydantic import BaseModel, Field
import json
import time
import asyncio


class VideoTimestamp(BaseModel):
    timestamp: str = Field(description="The timestamp in the video, e.g. MM:SS")
    description: str = Field(description="Description of what occurs at this timestamp")


class VideoDiarization(BaseModel):
    timestamp: str = Field(description="The timestamp when the dialogue starts, e.g. MM:SS")
    speaker: str = Field(description="Speaker label/name (e.g. Speaker 1, John, Narrator)")
    text: str = Field(description="The transcript of what was spoken")


class VideoAnalysis(BaseModel):
    summary: str = Field(description="Detailed overview and summary of the video content")
    timestamps: list[VideoTimestamp] = Field(description="List of key moments and their descriptions")
    diarization: list[VideoDiarization] = Field(description="Diarized transcript of who said what and when")


def process_video(file_path: str) -> tuple[str, list[dict], list[dict]]:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY is not set. Please add it to the backend/.env file.")

    client = genai.Client(api_key=api_key)
    print(f"[Video Processing] Uploading video to Gemini File API: {file_path}")
    video_file = client.files.upload(file=file_path)
    print(f"[Video Processing] File uploaded. Name: {video_file.name}. Waiting for processing...")

    try:
        while video_file.state.name == "PROCESSING":
            time.sleep(5)
            video_file = client.files.get(name=video_file.name)
            print(f"[Video Processing] File state: {video_file.state.name}")

        if video_file.state.name != "ACTIVE":
            raise ValueError(f"Video file processing failed with state: {video_file.state.name}")

        prompt = (
            "Analyze this video in detail. Provide:\n"
            "1. A comprehensive summary of the visual and spoken content.\n"
            "2. Key moments/timestamps with descriptions explaining what is happening or discussed.\n"
            "3. A detailed diarization speaker transcript showing who said what and when (timestamps and speaker identities, e.g., Speaker 1, Speaker 2, or names if mentioned).\n"
            "Generate the response strictly according to the requested JSON schema."
        )

        print("[Video Processing] Requesting video analysis from gemini-2.5-flash...")
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[video_file, prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=VideoAnalysis,
                temperature=0.2,
            )
        )

        result_data = json.loads(response.text)
        summary = result_data.get("summary", "")
        timestamps = result_data.get("timestamps", [])
        diarization = result_data.get("diarization", [])
        return summary, timestamps, diarization

    finally:
        try:
            client.files.delete(name=video_file.name)
            print(f"[Video Processing] Cleaned up Gemini API file: {video_file.name}")
        except Exception as e:
            print(f"[Video Processing] Failed to delete Gemini API file: {e}")


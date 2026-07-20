from fastapi import APIRouter, Depends, File, UploadFile, BackgroundTasks

from middleware.auth import get_current_user
from models.upload import UploadResponse
from services.upload_service import UploadService

router = APIRouter(prefix="/api/upload", tags=["upload"])


@router.post("/pdf", response_model=UploadResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    return await UploadService.handle_upload(current_user["id"], file, "pdf")


@router.post("/image", response_model=UploadResponse)
async def upload_image(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    return await UploadService.handle_upload(current_user["id"], file, "image")


@router.post("/audio", response_model=UploadResponse)
async def upload_audio(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    return await UploadService.handle_upload(current_user["id"], file, "audio")


@router.post("/video", response_model=UploadResponse)
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    return await UploadService.handle_upload(
        current_user["id"], file, "video", background_tasks
    )

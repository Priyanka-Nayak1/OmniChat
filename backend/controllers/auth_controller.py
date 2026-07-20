from fastapi import APIRouter, Depends

from middleware.auth import get_current_user
from models.auth import AuthResponse, SigninRequest, SignupRequest, UserResponse
from services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/signup", response_model=AuthResponse)
async def signup(data: SignupRequest):
    return await AuthService.signup(data)


@router.post("/signin", response_model=AuthResponse)
async def signin(data: SigninRequest):
    return await AuthService.signin(data)


@router.get("/me", response_model=UserResponse)
async def me(current_user: dict = Depends(get_current_user)):
    return await AuthService.me(current_user)

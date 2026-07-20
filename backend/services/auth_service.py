from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from jose import jwt
from passlib.context import CryptContext

from config.settings import settings
from models.auth import AuthResponse, SigninRequest, SignupRequest, UserResponse
from repositories.user_repository import UserRepository

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    @staticmethod
    def hash_password(password: str) -> str:
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain: str, hashed: str) -> bool:
        return pwd_context.verify(plain, hashed)

    @staticmethod
    def create_access_token(user_id: str, email: str, name: str) -> str:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
        payload = {"sub": user_id, "email": email, "name": name, "exp": expire}
        return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)

    @staticmethod
    def to_user_response(user: dict) -> UserResponse:
        return UserResponse(id=user["id"], name=user["name"], email=user["email"])

    @staticmethod
    async def signup(data: SignupRequest) -> AuthResponse:
        existing = await UserRepository.find_by_email(data.email)
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

        user = await UserRepository.create(
            name=data.name.strip(),
            email=data.email,
            password_hash=AuthService.hash_password(data.password),
        )
        token = AuthService.create_access_token(user["id"], user["email"], user["name"])
        return AuthResponse(user=AuthService.to_user_response(user), access_token=token)

    @staticmethod
    async def signin(data: SigninRequest) -> AuthResponse:
        user = await UserRepository.find_by_email(data.email)
        if not user or not AuthService.verify_password(data.password, user["password_hash"]):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

        token = AuthService.create_access_token(user["id"], user["email"], user["name"])
        return AuthResponse(user=AuthService.to_user_response(user), access_token=token)

    @staticmethod
    async def me(user: dict) -> UserResponse:
        return AuthService.to_user_response(user)

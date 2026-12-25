from fastapi import HTTPException, status
from app.models.user import User
from app.schemas.user import UserCreate, TokenResponse
from app.core.security import create_access_token, get_password_hash, verify_password


class AuthService:
    def __init__(self, db):
        self.db = db

    def get_user_by_email(self, email: str):
        return self.db.query(User).filter(User.email == email).first()

    def register(self, user_data: UserCreate):
        if self.get_user_by_email(user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

        user = User(
            full_name=user_data.full_name,
            email=user_data.email,
            hashed_password=get_password_hash(user_data.password),
            # Self-registration never grants a chosen role; admins assign roles via /users
            role="SALES_USER",
        )

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def login(self, email: str, password: str):
        user = self.get_user_by_email(email)

        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User account is inactive",
            )

        token = create_access_token(
            data={"sub": user.email, "role": user.role}
        )

        return TokenResponse(access_token=token, token_type="bearer")

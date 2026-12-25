from fastapi import HTTPException, status
from app.core.security import get_password_hash
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate, UserResponse


class UserService:
    def __init__(self, db):
        self.user_repository = UserRepository(db)
        self.db = db

    def get_user_by_email(self, email: str):
        return self.user_repository.get_by_email(email)

    def create_user(self, user_data: UserCreate):
        if self.get_user_by_email(user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )
        user = User(
            full_name=user_data.full_name,
            email=user_data.email,
            hashed_password=get_password_hash(user_data.password),
            role=user_data.role,
        )
        return self.user_repository.create(user)

    def get_users(self, skip: int = 0, limit: int = 100):
        return self.user_repository.get_all(skip=skip, limit=limit)

    def get_user(self, user_id: int):
        user = self.user_repository.get(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        return user

    def update_user(self, user_id: int, user_data: UserUpdate):
        user = self.get_user(user_id)
        update_data = user_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(user, key, value)
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete_user(self, user_id: int):
        return self.user_repository.delete(user_id)
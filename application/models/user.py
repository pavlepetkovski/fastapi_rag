from pydantic import BaseModel


class User(BaseModel):
    id: int
    username: str
    hashed_password: str
    is_active: bool = True


class UserCreate(BaseModel):
    username: str
    password: str

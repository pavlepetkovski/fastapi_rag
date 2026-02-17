from typing import Dict, Optional
from threading import Lock

from application.models.user import User
from application.core.security import hash_password, verify_password


class InMemoryUserRepository:
    def __init__(self):
        self._users: Dict[str, User] = {}
        self._id_counter = 1
        self._lock = Lock()

    def create_user(self, username: str, password: str) -> User:
        with self._lock:
            if username in self._users:
                raise ValueError("User already exists")

            user = User(id=self._id_counter, username=username, hashed_password=hash_password(password), is_active=True)
            self._users[username] = user
            self._id_counter += 1
            return user

    def get_by_username(self, username: str) -> Optional[User]:
        return self._users.get(username)

    def authenticate(self, username: str, password: str) -> Optional[User]:
        user = self.get_by_username(username)
        if not user:
            return None

        if not verify_password(password, user.hashed_password):
            return None

        return user

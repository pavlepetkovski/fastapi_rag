from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt

from application.core.config import ACCESS_TOKEN_EXPIRE_MINUTES, SECRET_KEY, ALGORITHM
from application.core.rate_limiter import limiter
from application.core.security import create_access_token
from application.core.dependencies import user_repo
from application.models.user import UserCreate

router = APIRouter(tags=["Auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


@router.post("/register", status_code=201)
def register(user: UserCreate):
    try:
        created = user_repo.create_user(user.username, user.password)
        return {"id": created.id, "username": created.username}
    except ValueError:
        raise HTTPException(status_code=400, detail="User already exists")


@router.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = user_repo.authenticate(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return {"access_token": token, "token_type": "bearer"}


def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                          detail="Invalid authentication credentials",
                                          headers={"WWW-Authenticate": "Bearer"})

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str | None = payload.get("sub")
        if not username:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = user_repo.get_by_username(username)
    if not user:
        raise credentials_exception

    try:
        limiter.try_acquire(user.id)
    except Exception as exc:
        if "Rate limit exceeded" in str(exc):
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                                detail="Rate limit exceeded. Please slow down.")
        else:
            raise

    return user

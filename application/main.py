import mlflow
from fastapi import FastAPI, Depends

from application.core.config import MLFLOW_TRACKING_URI
from application.api.health import router as health_router
from application.api.authentication import router as auth_router, get_current_user
from application.api.documents import router as documents_router
from application.api.question_answering import router as qa_router

app = FastAPI(title="FastAPI Starter")

mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(documents_router)
app.include_router(qa_router)


@app.get("/protected")
def protected(current_user=Depends(get_current_user)):
    return {
        "message": "Access granted",
        "user_id": current_user.id,
        "username": current_user.username,
    }
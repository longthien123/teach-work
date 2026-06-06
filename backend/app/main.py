from fastapi import FastAPI
from sqlalchemy import text
from app.core.database import Base, engine
from app.routes.auth_router import router as auth_router
from app.routes.class_router import router as class_router

app = FastAPI()

app.include_router(auth_router)
app.include_router(class_router)
# app/main.py

from fastapi import FastAPI
from .api import router

app = FastAPI(title="Resume Parser Microservice")
app.include_router(router)
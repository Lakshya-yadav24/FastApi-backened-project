from fastapi import FastAPI,status,Depends, Request, BackgroundTasks ,HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models import Product as ProductModel
from sqlalchemy.exc import IntegrityError
import models
import schemas
from routers import users, files, posts, products
import time
from fastapi.middleware.cors import CORSMiddleware
import logging

logger = logging.getLogger("uvicorn.error")
app = FastAPI()

origins = [
    "http://localhost:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Process-Time"]
)

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.perf_counter()

    response = await call_next(request)

    process_time = time.perf_counter() - start_time

    response.headers["X-Process-Time"] = str(process_time)

    return response


@app.middleware("http")
async def logging_middleware(request: Request, call_next):

    logger.info(
        "Incoming request: %s %s",
        request.method,
        request.url.path
    )

    try:
        response = await call_next(request)

    except Exception:
        logger.exception(
            "Unhandled exception: %s %s",
            request.method,
            request.url.path
        )
        raise

    logger.info(
        "Completed request: %s %s -> %s",
        request.method,
        request.url.path,
        response.status_code
    )

    return response

app.include_router(users.router)
app.include_router(posts.router)
app.include_router(products.router)
app.include_router(files.router)

@app.get("/")
def home():
    return {"message": "Hello, World!"}


@app.post("/send-notification")
def send_notification(
    message: str,
    background_tasks: BackgroundTasks
):
    background_tasks.add_task(write_notification, message)

    return {"message": "Notification sent successfully"}


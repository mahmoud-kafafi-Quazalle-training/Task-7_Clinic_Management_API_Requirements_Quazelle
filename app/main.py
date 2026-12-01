import logging
import sqlite3
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.database import initialize_database
from app.routers.specialties import router

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(title="Clinic Management API", lifespan=lifespan)


@app.exception_handler(sqlite3.Error)
async def handle_database_error(request: Request, error: sqlite3.Error):
    logger.error("SQLite operation failed", exc_info=error)
    return JSONResponse(
        status_code=500,
        content={"detail": "Could not save the specialty."},
    )


app.include_router(router)

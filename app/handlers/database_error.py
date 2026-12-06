import logging
import sqlite3
from fastapi import Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


async def handle_database_error(request: Request, error: sqlite3.Error) -> JSONResponse:
    logger.error("Database operation failed", exc_info=error)
    return JSONResponse(status_code=500, content={"detail": "Database operation failed."})

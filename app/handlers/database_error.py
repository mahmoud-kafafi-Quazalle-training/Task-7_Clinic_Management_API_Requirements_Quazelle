import logging
from sqlalchemy.exc import SQLAlchemyError
from fastapi import Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


# Return a clear API response for this error.
async def handle_database_error(request: Request, error: SQLAlchemyError) -> JSONResponse:
    logger.error("Database operation failed", exc_info=error)
    return JSONResponse(status_code=500, content={"detail": "Database operation failed."})

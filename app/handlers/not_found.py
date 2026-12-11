from fastapi import Request
from fastapi.responses import JSONResponse
from app.exceptions import NotFoundError


async def handle_not_found(request: Request, error: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(error)})

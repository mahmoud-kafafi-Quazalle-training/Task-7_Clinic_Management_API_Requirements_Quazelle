from fastapi import Request
from fastapi.responses import JSONResponse
from app.exceptions import InvalidInputError


async def handle_invalid_input(request: Request, error: InvalidInputError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(error)})

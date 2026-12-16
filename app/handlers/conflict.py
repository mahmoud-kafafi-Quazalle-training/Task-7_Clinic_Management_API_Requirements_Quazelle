from fastapi import Request
from fastapi.responses import JSONResponse
from app.exceptions import ConflictError


# Return a clear API response for this error.
async def handle_conflict(request: Request, error: ConflictError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(error)})

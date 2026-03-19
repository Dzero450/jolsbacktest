import logging
from uuid import uuid4

from fastapi import Request

logger = logging.getLogger("jolserik.auth")


async def request_logging_middleware(request: Request, call_next):
    request.state.request_id = str(uuid4())
    response = await call_next(request)
    logger.info(
        "request_id=%s method=%s path=%s status=%s",
        request.state.request_id,
        request.method,
        request.url.path,
        response.status_code,
    )
    return response

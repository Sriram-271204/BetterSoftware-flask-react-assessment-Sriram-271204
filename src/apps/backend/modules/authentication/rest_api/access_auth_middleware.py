from functools import wraps
from typing import Any, Callable

from flask import request

from modules.authentication.authentication_service import AuthenticationService
from modules.authentication.errors import (
    AuthorizationHeaderNotFoundError,
    InvalidAuthorizationHeaderError,
    UnauthorizedAccessError,
)


def access_auth_middleware(next_func: Callable) -> Callable:
    @wraps(next_func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            raise AuthorizationHeaderNotFoundError("Authorization header is missing.")

        parts = auth_header.split()

        if len(parts) != 2 or parts[0] != "Bearer":
            raise InvalidAuthorizationHeaderError("Invalid authorization header format.")

        auth_scheme, auth_token = parts

        auth_payload = AuthenticationService.verify_access_token(token=auth_token)

        # If route contains account_id param → enforce ownership
        if "account_id" in kwargs and auth_payload.account_id != kwargs["account_id"]:
            raise UnauthorizedAccessError("Unauthorized access.")

        # Attach account_id to request for further use
        setattr(request, "account_id", auth_payload.account_id)

        return next_func(*args, **kwargs)

    return wrapper

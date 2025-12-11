# modules/comment/errors.py
from modules.application.errors import AppError
from modules.comment.types import CommentErrorCode


class CommentNotFoundError(AppError):
    def __init__(self, comment_id: str) -> None:
        super().__init__(
            code=CommentErrorCode.NOT_FOUND,
            http_status_code=404,
            message=f"Comment with id {comment_id} not found.",
        )


class CommentBadRequestError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(
            code=CommentErrorCode.BAD_REQUEST,
            http_status_code=400,
            message=message,
        )


class CommentUnauthorizedError(AppError):
    def __init__(self, message: str = "You are not authorized to perform this action on this comment.") -> None:
        # use 401 to match tests expecting unauthorized when header missing
        super().__init__(
            code=CommentErrorCode.UNAUTHORIZED,
            http_status_code=401,
            message=message,
        )

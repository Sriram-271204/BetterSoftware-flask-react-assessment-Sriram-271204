# modules/comment/comment_service.py
from typing import List

from modules.comment.internal.comment_reader import CommentReader
from modules.comment.internal.comment_writer import CommentWriter
from modules.comment.types import (
    Comment,
    CommentDeletionResult,
    CreateCommentParams,
    DeleteCommentParams,
    GetCommentParams,
    GetCommentsForTaskParams,
    UpdateCommentParams,
)
from modules.comment.errors import CommentBadRequestError


class CommentService:
    MAX_CONTENT_LENGTH = 5000

    @staticmethod
    def validate_content(content: str) -> None:
        if content is None:
            raise CommentBadRequestError("Content is required")

        # Reject empty or whitespace-only content
        if content.strip() == "":
            raise CommentBadRequestError("Content must be between 1 and 5000 characters")

        if len(content) > CommentService.MAX_CONTENT_LENGTH:
            raise CommentBadRequestError("Content must be between 1 and 5000 characters")

    @staticmethod
    def create_comment(*, params: CreateCommentParams) -> Comment:
        CommentService.validate_content(params.content)
        return CommentWriter.create_comment(params=params)

    @staticmethod
    def get_comment(*, params: GetCommentParams) -> Comment:
        return CommentReader.get_comment(params=params)

    @staticmethod
    def get_comments_for_task(*, params: GetCommentsForTaskParams) -> List[Comment]:
        return CommentReader.get_comments_for_task(params=params)

    @staticmethod
    def update_comment(*, params: UpdateCommentParams) -> Comment:
        CommentService.validate_content(params.content)
        return CommentWriter.update_comment(params=params)

    @staticmethod
    def delete_comment(*, params: DeleteCommentParams) -> CommentDeletionResult:
        return CommentWriter.delete_comment(params=params)

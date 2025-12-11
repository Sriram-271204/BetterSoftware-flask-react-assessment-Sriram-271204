# modules/comment/internal/comment_writer.py
from datetime import datetime
from bson.objectid import ObjectId
from pymongo import ReturnDocument

from modules.comment.errors import CommentBadRequestError, CommentNotFoundError
from modules.comment.internal.comment_util import CommentUtil
from modules.comment.internal.store.comment_model import CommentModel
from modules.comment.internal.store.comment_repository import CommentRepository
from modules.comment.types import (
    Comment,
    CommentDeletionResult,
    CreateCommentParams,
    DeleteCommentParams,
    UpdateCommentParams,
)


class CommentWriter:

    @staticmethod
    def create_comment(*, params: CreateCommentParams) -> Comment:
        if not CommentUtil.validate_comment_content(params.content):
            raise CommentBadRequestError("Content must be between 1 and 5000 characters")
        comment_bson = CommentModel(
            task_id=params.task_id,
            account_id=params.account_id,
            content=params.content.strip(),
        ).to_bson()
        insert_result = CommentRepository.collection().insert_one(comment_bson)
        created_comment_bson = CommentRepository.collection().find_one({"_id": insert_result.inserted_id})
        return CommentUtil.convert_comment_bson_to_comment(created_comment_bson)

    @staticmethod
    def update_comment(*, params: UpdateCommentParams) -> Comment:
        if not CommentUtil.validate_comment_content(params.content):
            raise CommentBadRequestError("Content must be between 1 and 5000 characters")

        existing_comment = CommentRepository.collection().find_one(
            {"_id": ObjectId(params.comment_id), "active": True}
        )
        if existing_comment is None or existing_comment.get("account_id") != params.account_id:
            # For security, expose as not found
            raise CommentNotFoundError(comment_id=params.comment_id)

        updated_comment_bson = CommentRepository.collection().find_one_and_update(
            {"_id": ObjectId(params.comment_id), "account_id": params.account_id, "active": True},
            {"$set": {"content": params.content.strip(), "updated_at": datetime.utcnow()}},
            return_document=ReturnDocument.AFTER,
        )
        if updated_comment_bson is None:
            raise CommentNotFoundError(comment_id=params.comment_id)

        return CommentUtil.convert_comment_bson_to_comment(updated_comment_bson)

    @staticmethod
    def delete_comment(*, params: DeleteCommentParams) -> CommentDeletionResult:
        existing_comment = CommentRepository.collection().find_one(
            {"_id": ObjectId(params.comment_id), "active": True}
        )
        if existing_comment is None or existing_comment.get("account_id") != params.account_id:
            raise CommentNotFoundError(comment_id=params.comment_id)

        deletion_time = datetime.utcnow()
        updated_comment_bson = CommentRepository.collection().find_one_and_update(
            {"_id": ObjectId(params.comment_id), "account_id": params.account_id, "active": True},
            {"$set": {"active": False, "updated_at": deletion_time}},
            return_document=ReturnDocument.AFTER,
        )

        if updated_comment_bson is None:
            raise CommentNotFoundError(comment_id=params.comment_id)

        return CommentDeletionResult(comment_id=params.comment_id, deleted_at=deletion_time, success=True)

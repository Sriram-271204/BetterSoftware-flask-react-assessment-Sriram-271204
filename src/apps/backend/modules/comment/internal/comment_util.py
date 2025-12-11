# modules/comment/internal/comment_util.py
from datetime import datetime
from typing import Any, Dict

from bson import ObjectId

from modules.comment.types import Comment
from modules.comment.errors import CommentBadRequestError


class CommentUtil:
    MIN_LENGTH = 1
    MAX_LENGTH = 5000

    @staticmethod
    def validate_comment_content(content: str) -> bool:
        if content is None:
            return False

        if not isinstance(content, str):
            return False

        stripped = content.strip()
        if len(stripped) < CommentUtil.MIN_LENGTH:
            return False

        if len(stripped) > CommentUtil.MAX_LENGTH:
            return False

        return True

    @staticmethod
    def convert_comment_bson_to_comment(bson_doc: Dict[str, Any]) -> Comment:
        if bson_doc is None:
            raise CommentBadRequestError("Comment not found")

        _id = bson_doc.get("_id")
        id_str = str(_id) if _id else ""

        required_fields = [
            "task_id",
            "account_id",
            "content",
            "created_at",
            "updated_at",
        ]
        for field in required_fields:
            if bson_doc.get(field) is None:
                raise CommentBadRequestError(f"Missing field: {field}")

        return Comment(
            id=id_str,
            task_id=bson_doc["task_id"],
            account_id=bson_doc["account_id"],
            content=bson_doc["content"],
            created_at=bson_doc["created_at"],
            updated_at=bson_doc["updated_at"],
        )

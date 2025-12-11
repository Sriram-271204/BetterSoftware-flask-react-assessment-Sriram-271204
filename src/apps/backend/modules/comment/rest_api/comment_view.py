# modules/comment/rest_api/comment_view.py
from dataclasses import asdict
from typing import Optional
from flask import jsonify, request
from flask.typing import ResponseReturnValue
from flask.views import MethodView

from modules.authentication.rest_api.access_auth_middleware import access_auth_middleware
from modules.comment.comment_service import CommentService
from modules.comment.errors import CommentBadRequestError
from modules.comment.types import (
    CreateCommentParams,
    DeleteCommentParams,
    GetCommentParams,
    GetCommentsForTaskParams,
    UpdateCommentParams,
)


class CommentView(MethodView):

    @access_auth_middleware
    def post(self, account_id: str, task_id: str) -> ResponseReturnValue:
        json_data = request.get_json(silent=True)
        if json_data is None:
            raise CommentBadRequestError("Request body is required")

        content = json_data.get("content")
        if content is None:
            raise CommentBadRequestError("Content is required")

        params = CreateCommentParams(
            account_id=account_id,
            task_id=task_id,
            content=content,
        )
        created_comment = CommentService.create_comment(params=params)
        return jsonify(asdict(created_comment)), 201

    @access_auth_middleware
    def get(self, account_id: str, task_id: Optional[str] = None, comment_id: Optional[str] = None) -> ResponseReturnValue:
        # GET specific comment
        if comment_id is not None:
            params = GetCommentParams(account_id=account_id, comment_id=comment_id)
            comment = CommentService.get_comment(params=params)
            return jsonify(asdict(comment)), 200

        # GET comments for a task
        if task_id is not None:
            params = GetCommentsForTaskParams(account_id=account_id, task_id=task_id)
            comments = CommentService.get_comments_for_task(params=params)
            return jsonify([asdict(c) for c in comments]), 200

        raise CommentBadRequestError("Either task_id or comment_id must be provided")

    @access_auth_middleware
    def patch(self, account_id: str, comment_id: str) -> ResponseReturnValue:
        json_data = request.get_json(silent=True)
        if json_data is None:
            raise CommentBadRequestError("Request body is required")

        content = json_data.get("content")
        if content is None:
            raise CommentBadRequestError("Content is required")

        params = UpdateCommentParams(
            account_id=account_id,
            comment_id=comment_id,
            content=content,
        )
        updated_comment = CommentService.update_comment(params=params)
        return jsonify(asdict(updated_comment)), 200

    @access_auth_middleware
    def delete(self, account_id: str, comment_id: str) -> ResponseReturnValue:
        params = DeleteCommentParams(account_id=account_id, comment_id=comment_id)
        CommentService.delete_comment(params=params)
        # No content response expected by tests
        return "", 204

# tests/modules/comment/base_test_comment.py
import json
from typing import Tuple, List
from modules.comment.comment_service import CommentService
from modules.comment.internal.store.comment_repository import CommentRepository
from modules.comment.rest_api.comment_rest_api_server import CommentRestApiServer
from modules.comment.types import Comment, CreateCommentParams
from server import app
from tests.modules.task.base_test_task import BaseTestTask


class BaseTestComment(BaseTestTask):
    DEFAULT_COMMENT_CONTENT = "This is a test comment"

    def setup(self) -> None:
        super().setup()
        # register the comment blueprint (this registers routes with the Flask app)
        CommentRestApiServer.create()

    def tearDown(self) -> None:
        # clean up comment collection between tests
        CommentRepository.collection().delete_many({})
        super().tearDown()

    def get_comment_api_url(self, account_id: str, task_id: str) -> str:
        # Use relative path (app.test_client will use this)
        return f"/api/accounts/{account_id}/tasks/{task_id}/comments"

    def get_comment_by_id_api_url(self, account_id: str, comment_id: str) -> str:
        return f"/api/accounts/{account_id}/comments/{comment_id}"

    def create_test_comment(self, account_id: str, task_id: str, content: str = None) -> Comment:
        return CommentService.create_comment(
            params=CreateCommentParams(
                account_id=account_id,
                task_id=task_id,
                content=content or self.DEFAULT_COMMENT_CONTENT,
            )
        )

    def create_multiple_test_comments(self, account_id: str, task_id: str, count: int) -> List[Comment]:
        comments = []
        for i in range(count):
            comment = self.create_test_comment(
                account_id=account_id, task_id=task_id, content=f"Comment {i+1}"
            )
            comments.append(comment)
        return comments

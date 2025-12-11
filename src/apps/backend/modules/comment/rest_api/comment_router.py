#from modules/comment/rest_api/comment_router.py
from flask import Blueprint
from modules.comment.rest_api.comment_view import CommentView


class CommentRouter:
    @staticmethod
    def create_route(*, blueprint: Blueprint) -> Blueprint:
        # Create & list comments for a task
        blueprint.add_url_rule(
            "/accounts/<account_id>/tasks/<task_id>/comments",
            view_func=CommentView.as_view("comments_for_task"),
            methods=["POST", "GET"],
        )

        # Get, update, delete comment by ID
        blueprint.add_url_rule(
            "/accounts/<account_id>/comments/<comment_id>",
            view_func=CommentView.as_view("comment_by_id"),
            methods=["GET", "PATCH", "DELETE"],
        )

        return blueprint

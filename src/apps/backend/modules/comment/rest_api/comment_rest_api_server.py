# modules/comment/rest_api/comment_rest_api_server.py
from flask import Blueprint
from server import app
from modules.comment.rest_api.comment_router import CommentRouter


class CommentRestApiServer:
    @staticmethod
    def create() -> Blueprint:
        comment_api_blueprint = Blueprint("comment_api", __name__)
        CommentRouter.create_route(blueprint=comment_api_blueprint)

        # Register blueprint under /api prefix
        # If your server already registers with /api prefix globally, you may skip the prefix here.
        app.register_blueprint(comment_api_blueprint, url_prefix="/api")
        return comment_api_blueprint

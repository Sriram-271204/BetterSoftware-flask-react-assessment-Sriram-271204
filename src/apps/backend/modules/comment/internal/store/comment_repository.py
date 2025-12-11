# modules/comment/internal/store/comment_repository.py
from pymongo.collection import Collection
from pymongo.errors import OperationFailure

from modules.application.repository import ApplicationRepository
from modules.comment.internal.store.comment_model import CommentModel
from modules.logger.logger import Logger


COMMENT_VALIDATION_SCHEMA = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "task_id",
            "account_id",
            "content",
            "active",
            "created_at",
            "updated_at",
        ],
        "properties": {
            "task_id": {"bsonType": "string"},
            "account_id": {"bsonType": "string"},
            "content": {"bsonType": "string"},
            "active": {"bsonType": "bool"},
            "created_at": {"bsonType": "date"},
            "updated_at": {"bsonType": "date"},
        },
    }
}


class CommentRepository(ApplicationRepository):
    collection_name = CommentModel.get_collection_name()

    @classmethod
    def on_init_collection(cls, collection: Collection) -> bool:
        # Index for task queries
        collection.create_index(
            [("task_id", 1), ("active", 1)],
            name="task_id_active_index",
            partialFilterExpression={"active": True},
        )

        # Index for account ownership checks
        collection.create_index(
            [("account_id", 1), ("active", 1)],
            name="account_id_active_index",
            partialFilterExpression={"active": True},
        )

        add_validation_command = {
            "collMod": cls.collection_name,
            "validator": COMMENT_VALIDATION_SCHEMA,
            "validationLevel": "strict",
        }
        try:
            collection.database.command(add_validation_command)
        except OperationFailure as e:
            # Collection does not exist (code 26) — create it and apply validator
            if getattr(e, "code", None) == 26:
                collection.database.create_collection(cls.collection_name, validator=COMMENT_VALIDATION_SCHEMA)
            else:
                Logger.error(message=f"OperationFailure occurred for collection comments: {getattr(e, 'details', str(e))}")
        return True

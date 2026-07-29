import logging
import datetime
from typing import Any, List, Dict, Optional
from database import mongo_client, DB_NAME

logger = logging.getLogger(__name__)

class MongoMemoryManager:
    """
    MongoDB-backed conversation memory manager.
    Handles session creation, message persistence, and retrieval.
    """
    
    def __init__(self, collection_name: str = "sessions"):
        self.db = mongo_client[DB_NAME]
        self.collection = self.db[collection_name]
        # Create an index on session_id for faster retrieval if it doesn't exist
        self.collection.create_index("session_id", unique=True)

    def create_session(self, session_id: str) -> None:
        """
        Initializes a new session thread if it doesn't already exist.
        """
        try:
            if not self.collection.find_one({"session_id": session_id}):
                self.collection.insert_one({
                    "session_id": session_id,
                    "messages": [],
                    "created_at": datetime.datetime.now(),
                    "updated_at": datetime.datetime.now()
                })
                logger.info(f"New session created: {session_id}")
        except Exception as e:
            logger.error(f"Error creating session {session_id}: {e}", exc_info=True)
            raise

    def append_message(self, session_id: str, role: str, content: str) -> None:
        """
        Appends a message to the conversation history.
        """
        try:
            message = {
                "role": role,
                "content": content,
                "timestamp": datetime.datetime.now()
            }
            self.collection.update_one(
                {"session_id": session_id},
                {
                    "$push": {"messages": message},
                    "$set": {"updated_at": datetime.datetime.now()}
                },
                upsert=True
            )
        except Exception as e:
            logger.error(f"Error appending message to session {session_id}: {e}", exc_info=True)
            raise

    def get_recent_messages(self, session_id: str, limit: int = 10) -> List[Dict[str, str]]:
        """
        Retrieves the most recent messages formatted for OpenAI API.
        """
        try:
            session = self.collection.find_one({"session_id": session_id})
            if not session:
                return []
            
            messages = session.get("messages", [])
            # Return last 'limit' messages, stripped down to OpenAI requirements (role, content)
            return [
                {"role": m["role"], "content": m["content"]} 
                for m in messages[-limit:]
            ]
        except Exception as e:
            logger.error(f"Error retrieving messages for session {session_id}: {e}", exc_info=True)
            raise

    def clear_session(self, session_id: str) -> None:
        """
        Wipes the conversation history for a specific session.
        """
        try:
            self.collection.delete_one({"session_id": session_id})
            logger.info(f"Session cleared: {session_id}")
        except Exception as e:
            logger.error(f"Error clearing session {session_id}: {e}", exc_info=True)
            raise

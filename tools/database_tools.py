import datetime
import logging
from typing import Any, Dict, Optional
# database.py exports DBHelper (class) and the collection objects
from database import DBHelper, tasks_collection, contacts_collection

logger = logging.getLogger(__name__)

def _get_tasks_helper() -> DBHelper:
    """
    Private helper to initialize DBHelper and select the 'tasks' collection.
    """
    helper = DBHelper()
    helper.select_collection(collection_name='tasks')
    return helper

def save_task_to_db(task: Dict[str, Any]) -> Any:
    """
    Saves a task to the MongoDB 'tasks' collection.
    Adds 'status' and 'created_at' metadata if not present.
    """
    # Logic extracted from aiagent.py:save_task
    if 'status' not in task:
        task['status'] = 'pending'
    if 'created_at' not in task:
        task['created_at'] = datetime.datetime.now()
    
    try:
        helper = _get_tasks_helper()
        return helper.save(task)
    except Exception as e:
        logger.error(f"Error saving task to database: {e}", exc_info=True)
        raise

def find_contact_by_name(name: str) -> Optional[Dict[str, Any]]:
    """
    Finds a contact by name in the MongoDB 'contacts' collection.
    Logic extracted from calleragent.py:execute_pending_calls
    """
    try:
        # Using the exported contacts_collection directly for individual lookups
        return contacts_collection.find_one({'name': name.lower()})
    except Exception as e:
        logger.error(f"Error finding contact by name '{name}': {e}", exc_info=True)
        raise

def update_task_status(task_id: Any, update_fields: Dict[str, Any]) -> Any:
    """
    Updates a task's status and other fields in the MongoDB 'tasks' collection.
    Logic extracted from calleragent.py
    """
    try:
        helper = _get_tasks_helper()
        return helper.update(
            condition={'_id': task_id},
            document_to_update=update_fields
        )
    except Exception as e:
        logger.error(f"Error updating task status for id {task_id}: {e}", exc_info=True)
        raise

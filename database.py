import json
import logging
from typing import Any, Dict, List, Optional
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from pymongo.server_api import ServerApi

from config import DB_NAME, MONGODB_URI

# Define a logger for this module (relying on separate app-level logging configuration)
logger = logging.getLogger(__name__)

# Singleton MongoDB connection client - shared across the entire application process
mongo_client: MongoClient = MongoClient(MONGODB_URI, server_api=ServerApi('1'))
db = mongo_client[DB_NAME]

# Public database collection references (preserved for backward compatibility)
tasks_collection = db['tasks']
contacts_collection = db['contacts']


class DBHelper:
    """A helper class to simplify CRUD operations in MongoDB.

    Uses a single, shared MongoClient instance under the hood to ensure
    optimal connection pooling and prevent socket exhaustion.
    """

    def __init__(self, db_name: str = DB_NAME) -> None:
        """Initializes the database helper with a target database.

        Args:
            db_name: The target MongoDB database name.
        """
        self.client: MongoClient = mongo_client
        self.db = self.client[db_name]
        self.collection = None
        logger.info('[DBHelper] Connection Created using shared client')

    def select_collection(self, collection_name: str = 'users') -> None:
        """Sets the active collection for subsequent CRUD operations.

        Args:
            collection_name: The name of the target MongoDB collection.
        """
        self.collection = self.db[collection_name]
        logger.info('[DBHelper] Collection Selected: %s', collection_name)

    def save(self, document: Dict[str, Any]) -> Any:
        """Saves a single document into the active collection.

        Args:
            document: The dictionary representing the MongoDB document.

        Returns:
            The PyMongo InsertOneResult object.

        Raises:
            ValueError: If no active collection is selected.
            PyMongoError: If the write operation fails.
        """
        if self.collection is None:
            raise ValueError("[DBHelper] No collection has been selected. Call select_collection() first.")
        try:
            inserted_id = self.collection.insert_one(document)
            logger.info('[DBHelper] Document Saved. Id is: %s', inserted_id)
            return inserted_id
        except PyMongoError as e:
            logger.error('[DBHelper] Failed to save document: %s', e, exc_info=True)
            raise

    def save_many(self, documents: List[Dict[str, Any]]) -> Any:
        """Saves multiple documents in a single bulk operation.

        Args:
            documents: A list of dictionaries representing MongoDB documents.

        Returns:
            The PyMongo InsertManyResult object.

        Raises:
            ValueError: If no active collection is selected.
            PyMongoError: If the write operation fails.
        """
        if self.collection is None:
            raise ValueError("[DBHelper] No collection has been selected. Call select_collection() first.")
        try:
            inserted_id = self.collection.insert_many(documents)
            logger.info('[DBHelper] Documents Saved')
            return inserted_id
        except PyMongoError as e:
            logger.error('[DBHelper] Failed to save multiple documents: %s', e, exc_info=True)
            raise

    def retrieve(self, condition: Optional[Dict[str, Any]] = None) -> Any:
        """Retrieves documents from the active collection matching a query condition.

        Args:
            condition: A dictionary specifying query selection criteria. Defaults to None.

        Returns:
            A PyMongo cursor yielding matching documents.

        Raises:
            ValueError: If no active collection is selected.
            PyMongoError: If the read operation fails.
        """
        if self.collection is None:
            raise ValueError("[DBHelper] No collection has been selected. Call select_collection() first.")
        try:
            result = self.collection.find(condition)
            logger.info('[DBHelper] Documents Retrieved. result is: %s', result)
            return result
        except PyMongoError as e:
            logger.error('[DBHelper] Failed to retrieve documents: %s', e, exc_info=True)
            raise

    def update(self, condition: Optional[Dict[str, Any]] = None, document_to_update: Optional[Dict[str, Any]] = None) -> Any:
        """Updates a single document in the active collection matching the condition.

        Args:
            condition: A dictionary specifying query selection criteria. Defaults to None.
            document_to_update: A dictionary of key-values to set on the matched document.

        Returns:
            The PyMongo UpdateResult object.

        Raises:
            ValueError: If no active collection is selected.
            PyMongoError: If the update operation fails.
        """
        if self.collection is None:
            raise ValueError("[DBHelper] No collection has been selected. Call select_collection() first.")
        query_condition = condition if condition is not None else {}
        update_doc = document_to_update if document_to_update is not None else {}
        try:
            result = self.collection.update_one(
                query_condition,
                {
                    '$set': update_doc
                }
            )
            logger.info('[DBHelper] Document Updated: %s', result)
            return result
        except PyMongoError as e:
            logger.error('[DBHelper] Failed to update document: %s', e, exc_info=True)
            raise

    def delete(self, condition: Dict[str, Any]) -> Any:
        """Deletes a single document matching the condition from the active collection.

        Args:
            condition: A dictionary specifying query selection criteria.

        Returns:
            The PyMongo DeleteResult object.

        Raises:
            ValueError: If no active collection is selected.
            PyMongoError: If the deletion operation fails.
        """
        if self.collection is None:
            raise ValueError("[DBHelper] No collection has been selected. Call select_collection() first.")
        try:
            result = self.collection.delete_one(condition)
            logger.info('[DBHelper] Document Deleted: %s', result)
            return result
        except PyMongoError as e:
            logger.error('[DBHelper] Failed to delete document: %s', e, exc_info=True)
            raise


def save_contacts() -> None:
    """Helper utility function to load contacts from 'contacts.json' and save them.

    Opens the contact configuration file safely, parses it, validates data integrity,
    and performs a bulk save operation into the 'contacts' MongoDB collection.

    Raises:
        FileNotFoundError: If the contacts file is not found.
        json.JSONDecodeError: If the file contains invalid JSON structure.
        ValueError: If key metadata is missing or is empty.
        PyMongoError: If the MongoDB write operation fails.
    """
    try:
        with open('contacts.json', 'r', encoding='utf-8') as file:
            contacts_dictionary = json.load(file)

        logger.info('%s %s', contacts_dictionary, type(contacts_dictionary))

        # Validate that 'contacts' key exists and holds a list
        if 'contacts' not in contacts_dictionary or not isinstance(contacts_dictionary['contacts'], list):
            raise ValueError("The 'contacts' key is missing or is not a list in the JSON file.")

        # Capture List of Contacts from JSON
        contacts_to_save = contacts_dictionary['contacts']
        if not contacts_to_save:
            raise ValueError("The 'contacts' list is empty in the JSON file.")

        db_helper = DBHelper()
        db_helper.select_collection('contacts')
        db_helper.save_many(contacts_to_save)
        logger.info('Contacts Saved Successfully')
    except FileNotFoundError:
        logger.error("[save_contacts] The file 'contacts.json' was not found.")
        raise
    except json.JSONDecodeError as e:
        logger.error("[save_contacts] Malformed JSON in 'contacts.json': %s", e)
        raise
    except ValueError as e:
        logger.error("[save_contacts] Validation failed: %s", e)
        raise
    except PyMongoError as e:
        logger.error("[save_contacts] MongoDB database operation failed: %s", e)
        raise
    except Exception as e:
        logger.error("[save_contacts] An unexpected error occurred: %s", e, exc_info=True)
        raise

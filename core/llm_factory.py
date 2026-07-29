import logging
from typing import Any, List, Dict, Optional
from openai import OpenAI
from config import OPENAI_API_KEY

logger = logging.getLogger(__name__)

class LLMFactory:
    """
    Singleton factory to manage OpenAI client and configurations.
    Centralizes LLM interactions to ensure consistency across agents.
    """
    _instance: Optional[OpenAI] = None
    _default_model: str = "gpt-4o-mini"

    @classmethod
    def get_client(cls) -> OpenAI:
        """
        Returns the singleton OpenAI client instance.
        """
        if cls._instance is None:
            try:
                cls._instance = OpenAI(api_key=OPENAI_API_KEY)
                logger.info("OpenAI client initialized successfully in LLMFactory.")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}", exc_info=True)
                raise
        return cls._instance

    @classmethod
    def create_response(
        cls, 
        messages: List[Dict[str, str]], 
        tools: Optional[List[Dict[str, Any]]] = None,
        model: Optional[str] = None,
        **kwargs
    ) -> Any:
        """
        Standardized method to generate LLM responses.
        Uses the specific 'responses.create' pattern observed in the current aiagent.py.
        """
        client = cls.get_client()
        target_model = model or cls._default_model
        
        try:
            # Preserving the exact pattern used in aiagent.py for compatibility
            response = client.responses.create(
                model=target_model,
                input=messages,
                tools=tools,
                **kwargs
            )
            return response
        except Exception as e:
            logger.error(f"Error in LLM response generation: {e}", exc_info=True)
            raise

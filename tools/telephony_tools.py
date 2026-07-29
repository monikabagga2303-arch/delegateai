import logging
from typing import Any
from config import elevenlabs_client, ELEVENLABS_AGENT_ID, ELEVENLABS_PHONE_NUMBER_ID

logger = logging.getLogger(__name__)

def make_outbound_call(to_number: str, contact_name: str, task_summary: str) -> Any:
    """
    Triggers an outbound call using ElevenLabs/Twilio.
    Logic extracted from calleragent.py:execute_pending_calls
    """
    try:
        response = elevenlabs_client.conversational_ai.twilio.outbound_call(
            agent_id=ELEVENLABS_AGENT_ID,
            agent_phone_number_id=ELEVENLABS_PHONE_NUMBER_ID,
            to_number=to_number,
            conversation_initiation_client_data={
                'dynamic_variables': {
                    'contact_name': contact_name,
                    'task_summary': task_summary,
                }
            }
        )
        return response
    except Exception as e:
        logger.error(f"Error making outbound call to {to_number}: {e}", exc_info=True)
        raise

def get_conversation_details(conversation_id: str) -> Any:
    """
    Fetches details of a specific conversation from ElevenLabs.
    Logic extracted from calleragent.py:fetch_conversation_status
    """
    try:
        conversation = elevenlabs_client.conversational_ai.conversations.get(
            conversation_id=conversation_id
        )
        return conversation
    except Exception as e:
        logger.error(f"Error fetching conversation details for {conversation_id}: {e}", exc_info=True)
        raise

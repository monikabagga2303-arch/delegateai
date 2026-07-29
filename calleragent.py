import datetime
from database import tasks_collection
from tools.database_tools import find_contact_by_name, update_task_status
from tools.telephony_tools import make_outbound_call, get_conversation_details

def execute_pending_calls():

    result = []

    for task in tasks_collection.find(
                {
                    'status':'pending', 
                    'action': 'call'
                }
                ):
        print('task:', task)
        
        # Use extracted tool for contact lookup
        contact = find_contact_by_name(task['name'])

        if not contact:
            # Use extracted tool for task update
            update_task_status(
                task['_id'], 
                {'status': 'failed', 'error': 'contact not found'}
            )
            result.append(f"Call Failed for {task['title']}. Contact Not Found {task['name']}")

        else:
            # Use extracted tool for telephony
            response = make_outbound_call(
                to_number=contact['phone'],
                contact_name=task['name'],
                task_summary=task['description']
            )

            # Use extracted tool for task update
            update_task_status(
                task['_id'],
                {
                    'status': 'calling', 
                    'called_at': datetime.datetime.now(),
                    'conversation_id': response.conversation_id
                }
            )

            result.append(f"Call Placed for {task['title']} to {task['name']}")

    return result if result else ["No Pending Calls"]


def fetch_conversation_status():

    result = []
        
    for task in tasks_collection.find(
                {
                    'status':'calling', 
                }
                ):

        print('task:', task)

        # Use extracted tool for telephony status
        conversation = get_conversation_details(task['conversation_id'])

        if conversation.status == 'done':
            # Use extracted tool for task update
            update_task_status(
                task['_id'],
                {'status': 'completed'}
            )

        else:
            # Use extracted tool for task update
            update_task_status(
                task['_id'],
                {'status': 'pending'}
            )


    for task in tasks_collection.find(
                    {
                        'status':'completed', 
                    }
                    ):

        result.append(f"Task Completed: {task['title']} - {task['description']} - Called {task['name']} at {task['called_at']}")

    return result

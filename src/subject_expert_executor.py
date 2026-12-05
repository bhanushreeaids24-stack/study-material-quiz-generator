
import os
import asyncio
from dotenv import load_dotenv
from google import genai

from a2a.helpers import (
    get_message_text,
    new_task_from_user_message,
    new_text_message,
    new_text_part
)

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.tasks import TaskUpdater
from a2a.types import TaskState

load_dotenv()


class SubjectExpertExecutor(AgentExecutor):

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("Gemini API key not found in .env")

        self.client = genai.Client(api_key=api_key)

    async def execute(self, context: RequestContext, event_queue: EventQueue):

        if context.current_task:
            task = context.current_task
        else:
            task = new_task_from_user_message(context.message)
            await event_queue.enqueue_event(task)

        updater = TaskUpdater(
            event_queue=event_queue,
            task_id=task.id,
            context_id=task.context_id
        )

        await updater.update_status(
            state=TaskState.TASK_STATE_WORKING,
            message=new_text_message(
                "Subject Expert is analyzing the study material..."
            )
        )

        received_content = get_message_text(context.message)

        prompt = f"""
You are an academic Subject Matter Expert.

The message contains study material and a student's question.

Your responsibilities:
1. Read the supplied study material carefully.
2. Identify the student's question.
3. Answer in simple student-friendly English.
4. Use only facts supported by the supplied study material.
5. If the answer is not available in the material, clearly say:
   "This information is not available in the supplied study material."
6. Do not invent facts.

{received_content}

Now provide the answer.
"""

        try:
            response = await asyncio.to_thread(
                self.client.models.generate_content,
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            answer = response.text or "No answer was generated."

        except Exception as error:
            answer = f"Subject Expert error: {str(error)}"

        await updater.add_artifact(
            parts=[
                new_text_part(
                    text=answer,
                    media_type="text/plain"
                )
            ]
        )

        await updater.update_status(
            state=TaskState.TASK_STATE_COMPLETED,
            message=new_text_message(
                "Subject Expert completed the analysis."
            )
        )

    async def cancel(self, context, event_queue):
        raise NotImplementedError("Cancellation is not supported.")

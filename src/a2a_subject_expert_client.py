
import asyncio
import ast
import re

from a2a.client import (
    ClientConfig,
    ClientFactory,
    ClientCallContext
)
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest


async def ask_subject_expert_async(study_material, question):

    factory = ClientFactory(
        ClientConfig(streaming=True)
    )

    client = await factory.create_from_url(
        "http://127.0.0.1:9999"
    )

    message_text = (
        "Study Material:\n"
        + study_material
        + "\n\nStudent Question:\n"
        + question
        + "\n\nAnswer using only the supplied study material."
    )

    message = new_text_message(
        message_text,
        role=Role.ROLE_USER
    )

    request = SendMessageRequest(
        message=message
    )

    responses = []

    try:
        async for response in client.send_message(
            request,
            context=ClientCallContext(timeout=300)
        ):
            responses.append(str(response))

    finally:
        await client.close()

    for response in responses:
        if "artifact_update" in response:
            match = re.search(
                r'text:\s*("(?:\\.|[^"\\])*")',
                response,
                re.DOTALL
            )

            if match:
                return ast.literal_eval(
                    match.group(1)
                )

    return "Subject Expert did not return an answer."


def ask_subject_expert(study_material, question):

    return asyncio.run(
        ask_subject_expert_async(
            study_material,
            question
        )
    )


import asyncio

from a2a.client import ClientConfig, ClientFactory
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest


async def main():
    print("Connecting to Subject Expert...")

    factory = ClientFactory(ClientConfig(streaming=True))

    client = await factory.create_from_url(
        "http://127.0.0.1:9999"
    )

    # Sample study material
    study_context = """
    Retrieval-Augmented Generation (RAG) is an AI technique.
    It retrieves relevant information from a knowledge source
    and uses that information to generate accurate answers.
    RAG helps reduce incorrect or unsupported answers.
    """

    question = "What is a study material RAG system? Explain simply."

    # Send both the study material and the question
    message_text = (
        "Study Material:\n"
        + study_context
        + "\n\nStudent Question:\n"
        + question
        + "\n\nAnswer using only the supplied study material."
    )

    message = new_text_message(
        message_text,
        role=Role.ROLE_USER
    )

    request = SendMessageRequest(message=message)

    print("Sending study material and question through A2A...")

    try:
        async for response in client.send_message(request):
            print(response)
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())

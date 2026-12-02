
import uvicorn
from starlette.applications import Starlette

from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import (
    create_agent_card_routes,
    create_jsonrpc_routes
)
from a2a.server.tasks import InMemoryTaskStore

from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill
)

from src.subject_expert_executor import SubjectExpertExecutor


# Define the Subject Expert's skill
skill = AgentSkill(
    id="study_subject_expert",
    name="Study Subject Expert",
    description="Answers academic questions using supplied study material.",
    input_modes=["text/plain"],
    output_modes=["text/plain"],
    tags=["study", "subject-expert"],
    examples=["Explain this topic from the supplied notes."]
)


# Create the Agent Card
agent_card = AgentCard(
    name="Study Subject Expert",
    description="A specialist academic agent for the Study Material and Quiz Generator.",
    version="1.0.0",
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    capabilities=AgentCapabilities(streaming=True),
    supported_interfaces=[
        AgentInterface(
            protocol_binding="JSONRPC",
            url="http://127.0.0.1:9999",
            protocol_version="1.0"
        )
    ],
    skills=[skill]
)


# Connect the executor to the A2A server
request_handler = DefaultRequestHandler(
    agent_executor=SubjectExpertExecutor(),
    task_store=InMemoryTaskStore(),
    agent_card=agent_card
)


# Create the server routes
app = Starlette(
    routes=[
        *create_agent_card_routes(agent_card),
        *create_jsonrpc_routes(request_handler, "/")
    ]
)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9999)


from crewai import Agent


def create_subject_expert():

    subject_expert = Agent(
        role="Subject Matter Expert",
        goal=(
            "Provide clear academic explanations and verify "
            "concepts using the study material provided."
        ),
        backstory=(
            "You are a knowledgeable academic subject expert. "
            "You explain difficult concepts simply, answer "
            "student questions and identify information that "
            "cannot be verified from the supplied material."
        ),
        verbose=True,
        allow_delegation=False
    )

    return subject_expert

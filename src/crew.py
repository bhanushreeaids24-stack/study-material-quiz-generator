
from crewai import Crew, Process
from src.agents import create_agents
from src.tasks import create_tasks
from src.a2a_subject_expert_client import ask_subject_expert


def run_study_crew(study_material):

    print("\nConnecting Quiz Creator to A2A Subject Expert...")

    expert_question = (
        "Identify the important concepts and facts that can "
        "be used to create an accurate quiz."
    )

    expert_response = ask_subject_expert(
        study_material,
        expert_question
    )

    print("\nSubject Expert Response:")
    print(expert_response)

    content_analyst, quiz_creator, accuracy_reviewer = create_agents()

    analysis_task, quiz_task, review_task = create_tasks(
        content_analyst,
        quiz_creator,
        accuracy_reviewer
    )

    quiz_task.description += (
        "\n\nA2A Subject Expert's response:\n"
        + expert_response
        + "\nUse this response along with the supplied study material."
    )

    study_crew = Crew(
        agents=[
            content_analyst,
            quiz_creator,
            accuracy_reviewer
        ],
        tasks=[
            analysis_task,
            quiz_task,
            review_task
        ],
        process=Process.sequential,
        verbose=True
    )

    study_crew.kickoff(
        inputs={"study_material": study_material}
    )

    quiz_output = (
        quiz_task.output.raw
        if quiz_task.output
        else "Quiz was not generated."
    )

    review_output = (
        review_task.output.raw
        if review_task.output
        else "Accuracy review was not generated."
    )

    combined_result = (
        "## GENERATED QUIZ\n\n"
        + str(quiz_output)
        + "\n\n---\n\n"
        + "## ACCURACY REVIEW\n\n"
        + str(review_output)
    )

    return combined_result

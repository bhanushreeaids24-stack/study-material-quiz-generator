
import re
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from src.crew import run_study_crew


class StudyState(TypedDict):
    study_material: str
    result: str
    needs_human_review: bool
    review_reason: str


def generate_content(state: StudyState):
    print("\nStarting CrewAI agents through LangGraph...")

    result = run_study_crew(state["study_material"])

    return {"result": str(result)}


def check_accuracy(state: StudyState):
    result = state["result"]

    needs_review = False
    reason = "The Accuracy Reviewer found no unresolved issues."

    review_match = re.search(
        r"REVIEW_REQUIRED\s*:\s*YES",
        result,
        re.IGNORECASE
    )

    if review_match:
        needs_review = True
        reason = "The Accuracy Reviewer identified issues requiring human review."

    issues_match = re.search(
        r"UNRESOLVED_ISSUES\s*:\s*(.*?)(?:\n|$)",
        result,
        re.IGNORECASE
    )

    if issues_match:
        issues = issues_match.group(1).strip()
        if issues and issues.upper() != "NONE":
            needs_review = True
            reason = issues

    print("\nLangGraph accuracy check:", reason)

    return {
        "needs_human_review": needs_review,
        "review_reason": reason
    }


def route_result(state: StudyState):
    if state["needs_human_review"]:
        return "human_review"

    return "finish"


def human_review(state: StudyState):
    print("\nHuman review is required!")
    print(state["review_reason"])

    return {}


def create_workflow():
    graph = StateGraph(StudyState)

    graph.add_node("generate_content", generate_content)
    graph.add_node("check_accuracy", check_accuracy)
    graph.add_node("human_review", human_review)

    graph.add_edge(START, "generate_content")
    graph.add_edge("generate_content", "check_accuracy")

    graph.add_conditional_edges(
        "check_accuracy",
        route_result,
        {
            "human_review": "human_review",
            "finish": END
        }
    )

    graph.add_edge("human_review", END)

    return graph.compile()


def run_workflow(study_material):
    app = create_workflow()

    initial_state = {
        "study_material": study_material,
        "result": "",
        "needs_human_review": False,
        "review_reason": ""
    }

    return app.invoke(initial_state)


from crewai import Task


def create_tasks(content_analyst, quiz_creator, accuracy_reviewer):

    analysis_task = Task(
        description=(
            "Analyze the following study material:\n\n"
            "{study_material}\n\n"
            "Identify important topics, definitions and key concepts. "
            "Use only the supplied material. Include source page references wherever available."
        ),
        expected_output=(
            "A structured summary of important topics, definitions "
            "and key concepts with source page references."
        ),
        agent=content_analyst
    )

    quiz_task = Task(
        description=(
            "Create exactly 10 multiple-choice questions from the supplied study material.\n\n"
            "Study material:\n{study_material}\n\n"
            "Use the Content Analyst's findings to identify important topics.\n"
            "Use the A2A Subject Expert's response supplied in this task.\n"
            "Use four options (A, B, C, D), the correct answer, a short explanation "
            "and a source page reference wherever available. "
            "Do not invent facts or acronym expansions. Flag unsupported information."
        ),
        expected_output=(
            "Exactly 10 multiple-choice questions with four options, "
            "correct answers, explanations and source references."
        ),
        agent=quiz_creator,
        context=[analysis_task]
    )

    review_task = Task(
        description=(
            "Strictly review the study analysis and all quiz questions against "
            "the original study material.\n\n"
            "Study material:\n{study_material}\n\n"
            "Check every question, option, answer, explanation and source reference.\n\n"
            "IMPORTANT CHECKS:\n"
            "1. Do not accept any acronym expansion unless it is explicitly given "
            "in the study material.\n"
            "2. Check whether each question can be answered using the supplied text.\n"
            "3. Flag questions that are ambiguous or misleading.\n"
            "4. Check whether source page references are actually available.\n"
            "5. Do not claim that unsupported information is verified.\n"
            "6. Correct errors wherever possible.\n"
            "7. If any issue remains unresolved, require human review.\n\n"
            "At the very end of your report, include these exact machine-readable lines:\n"
            "REVIEW_REQUIRED: YES or NO\n"
            "UNRESOLVED_ISSUES: Write the issues, or NONE if there are no issues.\n"
            "Set REVIEW_REQUIRED to YES if any question is unsupported, ambiguous, "
            "misleading, or cannot be verified."
        ),
        expected_output=(
            "A strict accuracy report with corrections, unresolved issues, "
            "and the exact final lines REVIEW_REQUIRED and UNRESOLVED_ISSUES."
        ),
        agent=accuracy_reviewer,
        context=[analysis_task, quiz_task]
    )

    return analysis_task, quiz_task, review_task

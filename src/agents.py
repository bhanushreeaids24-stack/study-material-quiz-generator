
import os
from dotenv import load_dotenv
from crewai import Agent, LLM

load_dotenv()

llm = LLM(
    model="gemini/gemini-3.5-flash-lite",
    api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0.2
)

def create_agents():

    content_analyst = Agent(
        role="Content Analyst",
        goal="Analyze study material and identify important concepts.",
        backstory="You are an expert academic content analyst. You explain difficult topics in simple language using the provided study material.",
        llm=llm,
        verbose=True,
        allow_delegation=False
    )

    quiz_creator = Agent(
        role="Quiz Creator",
        goal="Create accurate multiple-choice questions from study material.",
        backstory="You are an experienced quiz creator. You create clear questions with four options, correct answers and explanations.",
        llm=llm,
        verbose=True,
        allow_delegation=False
    )

    accuracy_reviewer = Agent(
        role="Accuracy Reviewer",
        goal="Check study notes and quiz questions for accuracy.",
        backstory="You are a strict academic reviewer. You verify that every answer is supported by the supplied study material and identify errors.",
        llm=llm,
        verbose=True,
        allow_delegation=False
    )

    return content_analyst, quiz_creator, accuracy_reviewer

# Study Material and Quiz Generator

## Project Overview
The Study Material and Quiz Generator is an AI-powered application that helps students understand study materials and prepare for examinations.

Users can upload PDF documents, search for topics, generate AI-based study notes, and create multiple-choice quizzes with accuracy reviews.

The application uses multiple AI agents and a human approval process to improve the reliability of generated quizzes.

## Technologies Used
- Python
- Streamlit
- Google Gemini API
- CrewAI
- LangGraph
- A2A Protocol
- Retrieval-Augmented Generation (RAG)
- ChromaDB
- Sentence Transformers
- n8n
- Gmail Integration

## Main Features
1. PDF upload and text extraction.
2. RAG-based document processing and semantic search.
3. AI-generated study notes with source references.
4. Three CrewAI agents:
   - Content Analyst
   - Quiz Creator
   - Accuracy Reviewer
5. Separate A2A Subject Expert service.
6. LangGraph workflow orchestration and review routing.
7. Teacher approval and rejection.
8. n8n workflow for recording teacher decisions.
9. Gmail notification for approved quizzes.

## Project Workflow
1. Upload a PDF study document.
2. Extract and divide the document into text chunks.
3. Store the chunks in ChromaDB using embeddings.
4. Retrieve relevant content using RAG.
5. Generate study notes and quiz questions.
6. Use the A2A Subject Expert to provide specialist responses.
7. Review generated questions using the Accuracy Reviewer.
8. Route unresolved issues for human review.
9. Allow the teacher to approve or reject the quiz.
10. Store the decision in an n8n Data Table.
11. Send an email when the quiz is approved.

## Installation

Clone the repository:

```bash
git clone https://github.com/bhanushreeaids24-stack/study-material-quiz-generator.git
cd "Study Material and Quiz"
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Setup

Create a `.env` file in the project folder:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Never upload your actual API key to GitHub.

## Run the Application

Start the A2A Subject Expert server in one terminal:

```bash
python -m src.subject_expert_server
```

Start Streamlit in another terminal:

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal.

## n8n Integration

The n8n workflow receives teacher decisions through a webhook.

- Approved quizzes are stored in the Study Quiz Records Data Table and sent through Gmail.
- Rejected quizzes are stored in the Data Table without sending an approval email.

## Project Structure

```text
Study Material and Quiz/
│
├── app.py
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
│
├── data/
├── docs/
├── workflows/
│
└── src/
    ├── rag.py
    ├── agents.py
    ├── tasks.py
    ├── crew.py
    ├── workflow.py
    ├── subject_expert.py
    ├── subject_expert_executor.py
    ├── subject_expert_server.py
    ├── test_a2a_client.py
    └── a2a_subject_expert_client.py
```

## Conclusion

This project combines multi-agent AI, RAG, A2A communication, workflow orchestration, and human approval to create a reliable study material and quiz generation system.

import streamlit as st
from pypdf import PdfReader
from io import BytesIO
from dotenv import load_dotenv
from google import genai
from src.rag import build_vector_store, retrieve_relevant_chunks
from src.workflow import run_workflow
import os
import time
import requests

load_dotenv()

# Production n8n webhook URL
N8N_WEBHOOK_URL = "https://bhanushree.app.n8n.cloud/webhook/study-quiz"

st.set_page_config(
    page_title="Study Material and Quiz Generator",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Study Material and Quiz Generator")
st.write(
    "Upload your PDF, search topics, generate study notes "
    "and create reviewed quizzes using AI agents and RAG."
)

api_key = os.getenv("GEMINI_API_KEY")


def generate_ai_response(client, prompt):
    for attempt in range(3):
        try:
            return client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )
        except Exception as error:
            if "503" in str(error) and attempt < 2:
                time.sleep(5 * (2 ** attempt))
            else:
                raise


def send_to_n8n(payload):
    try:
        response = requests.post(
            N8N_WEBHOOK_URL,
            json=payload,
            timeout=20
        )
        response.raise_for_status()
        return True, response.text
    except requests.RequestException as error:
        return False, str(error)


uploaded_file = st.file_uploader(
    "Upload your study material (PDF)",
    type=["pdf"]
)

if uploaded_file is not None:

    try:
        reader = PdfReader(BytesIO(uploaded_file.getvalue()))

        st.success("PDF uploaded successfully!")
        st.info(f"Total pages: {len(reader.pages)}")

        page_contents = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            page_contents.append((page_number, text))

        document_text = "\n".join(
            f"Page {number}:\n{text}"
            for number, text in page_contents
        )

        if st.button("Process PDF for RAG"):
            with st.spinner("Creating RAG database..."):

                collection = build_vector_store(
                    page_contents,
                    uploaded_file.name
                )

                if collection is not None:
                    st.session_state["rag_collection"] = collection
                    st.session_state["source_name"] = uploaded_file.name

                    st.success(
                        f"RAG database created successfully! "
                        f"{collection.count()} text chunks stored."
                    )
                else:
                    st.error("No readable text found in the PDF.")

        st.divider()

        st.subheader("🔍 Search Your Study Material")

        query = st.text_input("Enter a topic or question")

        if query:
            if "rag_collection" in st.session_state:

                results = retrieve_relevant_chunks(
                    st.session_state["rag_collection"],
                    query,
                    top_k=3
                )

                if results:
                    st.success(
                        f"Found {len(results)} relevant passages."
                    )

                    for result in results:
                        with st.expander(
                            f"Source: {result['source']} | "
                            f"Page {result['page']}"
                        ):
                            st.write(result["text"])
                else:
                    st.warning("No relevant passages found.")

            else:
                st.warning("Please process your PDF for RAG first.")

        st.divider()

        st.subheader("🤖 AI Study Notes")

        if st.button("Generate Study Notes"):

            if not api_key:
                st.error("Gemini API key not found. Check your .env file.")

            elif "rag_collection" not in st.session_state:
                st.warning("Please process your PDF for RAG first.")

            else:
                try:
                    client = genai.Client(api_key=api_key)

                    retrieved = retrieve_relevant_chunks(
                        st.session_state["rag_collection"],
                        "Important topics and concepts for study notes",
                        top_k=8
                    )

                    context = "\n\n".join(
                        f"Source: {item['source']}, "
                        f"Page: {item['page']}\n{item['text']}"
                        for item in retrieved
                    )

                    notes_prompt = (
                        "Create clear, beginner-friendly study notes "
                        "using ONLY the retrieved study material below. "
                        "Use headings, bullet points, definitions and "
                        "simple explanations. Include source file name "
                        "and page citations for important points. "
                        "If information is missing, say so. "
                        "Do not invent facts.\n\n"
                        + context
                    )

                    with st.spinner("Generating study notes..."):
                        response = generate_ai_response(
                            client,
                            notes_prompt
                        )

                    if response.text:
                        st.success("Study notes generated!")
                        st.markdown(response.text)
                    else:
                        st.warning("The AI returned an empty response.")

                except Exception as error:
                    st.error(f"Gemini error: {error}")

        st.divider()

        st.subheader("📝 Multi-Agent AI Quiz Generator")

        st.write(
            "CrewAI agents create and review your quiz. "
            "The Subject Expert is contacted through A2A, "
            "and LangGraph checks whether human review is needed."
        )

        if st.button("Generate Quiz with AI Agents"):

            if "rag_collection" not in st.session_state:
                st.warning("Please process your PDF for RAG first.")

            else:
                try:
                    retrieved = retrieve_relevant_chunks(
                        st.session_state["rag_collection"],
                        "Important concepts, definitions and facts for a quiz",
                        top_k=10
                    )

                    if not retrieved:
                        st.warning("No relevant study material was retrieved.")

                    else:
                        study_context = "\n\n".join(
                            f"Source: {item['source']}, "
                            f"Page: {item['page']}\n{item['text']}"
                            for item in retrieved
                        )

                        with st.spinner(
                            "A2A Subject Expert and CrewAI agents "
                            "are generating and reviewing your quiz..."
                        ):
                            workflow_result = run_workflow(study_context)

                        st.session_state["quiz_workflow_result"] = workflow_result
                        st.session_state["teacher_decision"] = "Pending"
                        st.session_state["n8n_status"] = None

                        st.success("Multi-agent quiz generation completed!")

                except Exception as error:
                    st.error(f"Quiz generation error: {error}")

        if "quiz_workflow_result" in st.session_state:

            workflow_result = st.session_state["quiz_workflow_result"]

            full_result = str(workflow_result.get("result", ""))

            needs_review = workflow_result.get(
                "needs_human_review", False
            )

            quiz_output, _, review_output = full_result.partition(
                "## ACCURACY REVIEW"
            )

            st.divider()
            st.subheader("📋 Generated Quiz")

            quiz_output = quiz_output.replace(
                "## GENERATED QUIZ", ""
            ).strip()

            st.markdown(quiz_output)

            st.divider()
            st.subheader("🔎 Accuracy Review")

            st.markdown(review_output.strip())

            if needs_review:
                st.warning(
                    "Human review required: "
                    + workflow_result.get(
                        "review_reason",
                        "The reviewer identified unresolved issues."
                    )
                )
            else:
                st.success(
                    "The Accuracy Reviewer did not identify "
                    "any unresolved issues."
                )

            st.divider()
            st.subheader("👩‍🏫 Teacher Approval")

            st.write(
                "Please check the generated quiz and accuracy report "
                "before making the final decision."
            )

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Approve Quiz", key="approve_quiz"):
                    payload = {
                        "teacher_decision": "Approved",
                        "quiz": quiz_output,
                        "accuracy_review": review_output.strip(),
                        "needs_human_review": needs_review,
                        "review_reason": workflow_result.get(
                            "review_reason", ""
                        ),
                        "source": st.session_state.get(
                            "source_name", "Unknown"
                        )
                    }

                    success, message = send_to_n8n(payload)

                    st.session_state["teacher_decision"] = "Approved"
                    st.session_state["n8n_status"] = (
                        ("success", message)
                        if success
                        else ("error", message)
                    )

            with col2:
                if st.button("Reject Quiz", key="reject_quiz"):
                    payload = {
                        "teacher_decision": "Rejected",
                        "quiz": quiz_output,
                        "accuracy_review": review_output.strip(),
                        "needs_human_review": needs_review,
                        "review_reason": workflow_result.get(
                            "review_reason", ""
                        ),
                        "source": st.session_state.get(
                            "source_name", "Unknown"
                        )
                    }

                    success, message = send_to_n8n(payload)

                    st.session_state["teacher_decision"] = "Rejected"
                    st.session_state["n8n_status"] = (
                        ("success", message)
                        if success
                        else ("error", message)
                    )

            decision = st.session_state.get(
                "teacher_decision", "Pending"
            )

            if decision == "Approved":
                st.success("Teacher approved the quiz!")

            elif decision == "Rejected":
                st.error("Teacher rejected the quiz.")

            else:
                st.info("Waiting for teacher approval.")

            n8n_status = st.session_state.get("n8n_status")

            if n8n_status:
                if n8n_status[0] == "success":
                    st.success("Teacher decision successfully sent to n8n!")
                else:
                    st.error(
                        "Could not send the decision to n8n: "
                        + n8n_status[1]
                    )

                    if st.button("Retry sending to n8n"):
                        retry_payload = {
                            "teacher_decision": decision,
                            "quiz": quiz_output,
                            "accuracy_review": review_output.strip(),
                            "needs_human_review": needs_review,
                            "review_reason": workflow_result.get(
                                "review_reason", ""
                            ),
                            "source": st.session_state.get(
                                "source_name", "Unknown"
                            )
                        }

                        success, message = send_to_n8n(retry_payload)

                        st.session_state["n8n_status"] = (
                            ("success", message)
                            if success
                            else ("error", message)
                        )
                        st.rerun()

        st.divider()

        st.subheader("📖 All Extracted Study Material")

        for page_number, text in page_contents:
            with st.expander(f"Page {page_number}"):
                st.write(
                    text if text.strip()
                    else "No readable text found."
                )

    except Exception as error:
        st.error(f"Could not read this PDF: {error}")

else:
    st.info("Please upload a PDF file to get started.")

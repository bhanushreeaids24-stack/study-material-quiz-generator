
import chromadb
from sentence_transformers import SentenceTransformer

# Load the sentence embedding model
_model = None


def get_embedding_model():
    global _model

    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")

    return _model


def split_into_chunks(text, chunk_size=800, overlap=150):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def build_vector_store(page_contents, source_name):
    model = get_embedding_model()

    client = chromadb.PersistentClient(path="chroma_db")

    # Recreate the collection for the newly uploaded PDF
    try:
        client.delete_collection("study_material")
    except Exception:
        pass

    collection = client.create_collection(
        name="study_material"
    )

    documents = []
    metadatas = []
    ids = []

    for page_number, page_text in page_contents:
        chunks = split_into_chunks(page_text)

        for chunk_number, chunk in enumerate(chunks):
            documents.append(chunk)

            metadatas.append({
                "source": source_name,
                "page": page_number
            })

            ids.append(
                f"page_{page_number}_chunk_{chunk_number}"
            )

    if not documents:
        return None

    embeddings = model.encode(documents).tolist()

    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return collection


def retrieve_relevant_chunks(collection, question, top_k=3):
    model = get_embedding_model()

    question_embedding = model.encode(
        [question]
    ).tolist()

    results = collection.query(
        query_embeddings=question_embedding,
        n_results=min(top_k, collection.count())
    )

    retrieved_chunks = []

    if results["documents"]:
        for document, metadata in zip(
            results["documents"][0],
            results["metadatas"][0]
        ):
            retrieved_chunks.append({
                "text": document,
                "source": metadata["source"],
                "page": metadata["page"]
            })

    return retrieved_chunks

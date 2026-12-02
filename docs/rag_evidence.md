# RAG Evidence

## Sample Document
BRMK557-module-1-pdf.pdf

## RAG Implementation
- PDF text is extracted using PyPDF.
- Text is divided into smaller chunks.
- Sentence Transformers generates embeddings.
- ChromaDB stores the document chunks and embeddings.
- Relevant chunks are retrieved using semantic similarity.

## Source References
The application displays the source PDF filename and page numbers for retrieved content.

## Verification
RAG retrieval was tested using the uploaded study material.
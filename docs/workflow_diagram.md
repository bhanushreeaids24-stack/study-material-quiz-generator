
# System Workflow Diagram

```mermaid
flowchart TD
    A[Upload PDF] --> B[Extract Text]
    B --> C[RAG and ChromaDB]
    C --> D[Retrieve Relevant Content]
    D --> E[Content Analyst]
    E --> F[Quiz Creator]
    F <--> G[A2A Subject Expert]
    F --> H[Accuracy Reviewer]
    H --> I{Human Review Needed?}
    I -->|Yes| J[Teacher Review]
    I -->|No| K[Teacher Approval]
    J --> K
    K --> L{Approved?}
    L -->|Yes| M[n8n Data Table]
    M --> N[Gmail Notification]
    L -->|No| O[n8n Data Table]
```

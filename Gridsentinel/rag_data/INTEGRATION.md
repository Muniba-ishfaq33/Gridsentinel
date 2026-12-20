
# GridSentinel AI: RAG Module Integration

## Module: Member 4, RAG and Data Engineer

### Available functions

#### 1. Search protection documents

```python
from rag_search import search_docs

results = search_docs(
    "What causes an overcurrent fault?",
    top_k=5
)
```

Returns a list containing:
- text
- source
- page
- distance

#### 2. Find similar historical incidents

```python
from incident_search import find_similar_incidents

results = find_similar_incidents(
    "Distribution feeder tripped due to earth fault",
    top_k=3
)
```

Returns a list containing:
- incident_id
- equipment
- fault_type
- cause
- action
- outcome
- description
- distance

### Database information

Document collection:
`gridsentinel_documents`

Incident collection:
`gridsentinel_incidents`

Vector database:
`chroma_db/`

Embedding model:
`sentence-transformers/all-MiniLM-L6-v2`

Embedding dimensions:
`384`

### Dependencies

Install with:

```bash
pip install -r requirements.txt
```

### Important notes

- Run `python ingest.py` after adding or updating PDF documents.
- Run `python incident_search.py` after adding or updating incident records.
- Both functions use local ChromaDB storage.
- Incident records in this prototype are simulated.
- Retrieved actions are historical references, not approved switching commands.
- Switching decisions must be validated by the grid logic and approved by the operator.

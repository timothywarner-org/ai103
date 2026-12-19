# Episode 26: Create a Knowledge Mining Solution with Azure AI Search

## Overview
This module demonstrates enterprise search and knowledge mining using **Azure AI Search** (`azure-search-documents`):
1. **Index Schema Attributes**: Configures field flags (`searchable`, `filterable`, `sortable`, `facetable`, `retrievable`) according to enterprise indexing best practices.
2. **Hybrid Search Execution**: Executes combined lexical keyword matching and high-dimensional vector search with OData filters (`$filter=locations/any(...)`).
3. **Multimodal RAG Grounding**: Queries indexed documents containing verbalized image captions and entity tags.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-26-Knowledge-Mining-Azure-Search
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your Search Service endpoint and index name:
   ```ini
   AZURE_SEARCH_ENDPOINT=https://<your-search-service>.search.windows.net
   AZURE_SEARCH_INDEX_NAME=margies-travel-documents
   ```

---

## Running the Azure AI Search Client

Execute the search script:
```bash
python azure_ai_search_query.py
```

### Script Execution Sequence
- Connects to Azure AI Search using Entra ID credentials (`DefaultAzureCredential`).
- Submits a hybrid query: *"historic boutique hotels with rooftop views"*.
- Dispatches vector query against `content_vector` and filters by location (`New York` or `San Francisco`).
- Displays ranked hits with extracted titles, key phrases, and verbalized image tags.

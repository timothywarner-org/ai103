"""
AI-103 Episode 26: Azure AI Search Hybrid Query Client
Demonstrates lexical BM25 matching, vector search, and OData filtering over enriched indexes.
"""

import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizableTextQuery

load_dotenv()

def main() -> None:
    endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
    index_name = os.getenv("AZURE_SEARCH_INDEX_NAME", "margies-travel-documents")

    if not endpoint:
        print("[ERROR] AZURE_SEARCH_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 26: Azure AI Search Hybrid Query & RAG Grounding")
    print("=" * 65)
    print(f"Connecting to Search Service: {endpoint}")
    print(f"Target Search Index:          '{index_name}'\n")

    client = SearchClient(
        endpoint=endpoint,
        index_name=index_name,
        credential=DefaultAzureCredential()
    )

    query_text = "historic boutique hotels with city view and rooftop amenities"
    print(f"User Query > \"{query_text}\"")
    print("Executing Hybrid (Keyword BM25 + Vector) Query with OData Location Filter...\n")

    try:
        vector_query = VectorizableTextQuery(
            text=query_text,
            k_nearest_neighbors=3,
            fields="content_vector"
        )

        results = client.search(
            search_text=query_text,
            vector_queries=[vector_query],
            select=["title", "locations", "key_phrases"],
            filter="locations/any(l: l eq 'New York' or l eq 'San Francisco')",
            top=3
        )

        print("=" * 65)
        print("  RANKED SEARCH RESULTS")
        print("=" * 65)

        found_docs = False
        for rank, doc in enumerate(results, start=1):
            found_docs = True
            title = doc.get("title", "Untitled Document")
            locs = ", ".join(doc.get("locations", [])) or "None listed"
            phrases = ", ".join(doc.get("key_phrases", [])[:5]) or "None extracted"

            print(f"Hit #{rank}: {title}")
            print(f"  Locations:   {locs}")
            print(f"  Key Phrases: {phrases}\n")

        if not found_docs:
            print("[Notice]: Search query completed; no matching documents returned.")

    except Exception as exc:
        print(f"Search query execution failed: {exc}")

if __name__ == "__main__":
    main()

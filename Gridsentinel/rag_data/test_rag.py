
from rag_search import search_docs
from incident_search import find_similar_incidents

query = (
    "A distribution feeder has tripped due to overcurrent. "
    "What protection information and previous incidents are relevant?"
)

print("\n========== PROTECTION DOCUMENT SEARCH ==========")

documents = search_docs(query, top_k=3)

for item in documents:
    print("\nSource:", item["source"])
    print("Page:", item["page"])
    print("Text:", item["text"][:300])


print("\n========== SIMILAR INCIDENT SEARCH ==========")

incidents = find_similar_incidents(query, top_k=3)

for item in incidents:
    print("\nIncident:", item["incident_id"])
    print("Fault:", item["fault_type"])
    print("Cause:", item["cause"])
    print("Action:", item["action"])
    print("Outcome:", item["outcome"])


print("\nGRID SENTINEL RAG TEST COMPLETED")

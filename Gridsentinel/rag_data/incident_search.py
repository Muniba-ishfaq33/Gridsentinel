
import json
import chromadb
from sentence_transformers import SentenceTransformer

# Configuration
DB_FOLDER = "chroma_db"
DATA_FILE = "data/incidents.json"
COLLECTION_NAME = "gridsentinel_incidents"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Load embedding model
print("Loading incident search model...")
model = SentenceTransformer(MODEL_NAME)

# Connect to ChromaDB
client = chromadb.PersistentClient(path=DB_FOLDER)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)


def load_incidents():
    """Load simulated incident records from JSON."""

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def index_incidents():
    """Generate embeddings and store incident records."""

    incidents = load_incidents()

    texts = []

    for incident in incidents:
        text = (
            f"Equipment: {incident['equipment']}. "
            f"Fault type: {incident['fault_type']}. "
            f"Symptoms: {incident['symptoms']}. "
            f"Cause: {incident['cause']}. "
            f"Action: {incident['action']}. "
            f"Outcome: {incident['outcome']}."
        )
        texts.append(text)

    embeddings = model.encode(
        texts,
        show_progress_bar=False
    ).tolist()

    collection.upsert(
        ids=[item["id"] for item in incidents],
        documents=texts,
        embeddings=embeddings,
        metadatas=[
            {
                "incident_id": item["id"],
                "equipment": item["equipment"],
                "fault_type": item["fault_type"],
                "cause": item["cause"],
                "action": item["action"],
                "outcome": item["outcome"]
            }
            for item in incidents
        ]
    )

    print(f"Successfully indexed {len(incidents)} incidents.")
    print("Incident database records:", collection.count())


def find_similar_incidents(query, top_k=3):
    """Find historical incidents similar to a fault description."""

    total = collection.count()

    if total == 0:
        return []

    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, total)
    )

    matches = []

    for i in range(len(results["documents"][0])):
        metadata = results["metadatas"][0][i]

        matches.append({
            "incident_id": metadata["incident_id"],
            "equipment": metadata["equipment"],
            "fault_type": metadata["fault_type"],
            "cause": metadata["cause"],
            "action": metadata["action"],
            "outcome": metadata["outcome"],
            "description": results["documents"][0][i],
            "distance": results["distances"][0][i]
        })

    return matches


def save_incident_report(query, results):
    """Save similar incident results as Markdown."""

    with open(
        "similar_incidents.md",
        "w",
        encoding="utf-8"
    ) as file:

        file.write("# GridSentinel AI: Similar Incident Report\n\n")
        file.write(f"**Fault query:** {query}\n\n")
        file.write(f"**Matches found:** {len(results)}\n\n")

        for index, incident in enumerate(results, 1):
            file.write(f"## Match {index}: {incident['incident_id']}\n\n")
            file.write(f"- **Equipment:** {incident['equipment']}\n")
            file.write(f"- **Fault:** {incident['fault_type']}\n")
            file.write(f"- **Cause:** {incident['cause']}\n")
            file.write(f"- **Recommended historical action:** {incident['action']}\n")
            file.write(f"- **Historical outcome:** {incident['outcome']}\n")
            file.write(f"- **Similarity distance:** {incident['distance']:.4f}\n\n")
            file.write("---\n\n")

        file.write(
            "\n*Note: These are simulated historical records. "
            "They are references for operator review, not automatic "
            "switching instructions.*\n"
        )


if __name__ == "__main__":

    # Build or update the incident database
    index_incidents()

    # Test query
    question = (
        "A distribution feeder tripped because of an earth fault "
        "and residual current was detected."
    )

    results = find_similar_incidents(question)

    print("\nSIMILAR INCIDENTS:\n")

    for incident in results:
        print("Incident:", incident["incident_id"])
        print("Equipment:", incident["equipment"])
        print("Fault:", incident["fault_type"])
        print("Cause:", incident["cause"])
        print("Action:", incident["action"])
        print("Outcome:", incident["outcome"])
        print("-" * 45)

    save_incident_report(question, results)

    print("\nMarkdown report saved: similar_incidents.md")

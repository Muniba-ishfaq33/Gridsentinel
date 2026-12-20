
import chromadb
from sentence_transformers import SentenceTransformer

# Configuration
DB_FOLDER = "chroma_db"
COLLECTION_NAME = "gridsentinel_documents"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

print("Loading RAG search system...")

model = SentenceTransformer(MODEL_NAME)

client = chromadb.PersistentClient(path=DB_FOLDER)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)


def search_docs(query, top_k=5):
    """Search protection manuals for relevant information."""

    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count())
    )

    matches = []

    for i in range(len(results["documents"][0])):
        matches.append({
            "text": results["documents"][0][i],
            "source": results["metadatas"][0][i]["source"],
            "page": results["metadatas"][0][i]["page"],
            "distance": results["distances"][0][i]
        })

    return matches


def save_results_markdown(query, results):
    """Save search results as a Markdown file."""

    with open("search_results.md", "w", encoding="utf-8") as file:
        file.write("# GridSentinel AI: Document Search Results\n\n")
        file.write(f"**Query:** {query}\n\n")

        for i, result in enumerate(results, 1):
            file.write(f"## Result {i}\n\n")
            file.write(f"**Source:** {result['source']}\n\n")
            file.write(f"**Page:** {result['page']}\n\n")
            file.write(f"**Distance:** {result['distance']:.4f}\n\n")
            file.write(result["text"] + "\n\n")
            file.write("---\n\n")


if __name__ == "__main__":

    question = "What is overcurrent protection in medium voltage networks?"

    results = search_docs(question)

    print("\nSEARCH RESULTS:\n")

    for result in results:
        print("Source:", result["source"])
        print("Page:", result["page"])
        print("Text:", result["text"][:400])
        print("-" * 50)

    save_results_markdown(question, results)

    print("\nMarkdown report saved as search_results.md")

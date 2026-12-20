
import os
import pymupdf
import chromadb
from sentence_transformers import SentenceTransformer

# Project settings
PDF_FOLDER = "documents"
DB_FOLDER = "chroma_db"
COLLECTION_NAME = "gridsentinel_documents"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

CHUNK_SIZE = 200
CHUNK_OVERLAP = 40
BATCH_SIZE = 32


def extract_pdf_chunks(pdf_path):
    """Extract text from a PDF and split it into overlapping chunks."""

    pdf = pymupdf.open(pdf_path)
    chunks = []

    for page_number, page in enumerate(pdf):
        text = page.get_text().strip()

        if not text:
            continue

        words = text.split()
        start = 0

        while start < len(words):
            chunk_words = words[start:start + CHUNK_SIZE]
            chunk_text = " ".join(chunk_words)

            if len(chunk_text) > 50:
                chunks.append({
                    "text": chunk_text,
                    "page": page_number + 1,
                    "source": os.path.basename(pdf_path)
                })

            start += CHUNK_SIZE - CHUNK_OVERLAP

    pdf.close()
    return chunks


def main():
    print("Loading embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    print("Embedding model loaded!")

    client = chromadb.PersistentClient(path=DB_FOLDER)

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

    pdf_files = [
        f for f in os.listdir(PDF_FOLDER)
        if f.lower().endswith(".pdf")
    ]

    if not pdf_files:
        print("No PDF documents found!")
        return

    all_chunks = []

    for filename in pdf_files:
        pdf_path = os.path.join(PDF_FOLDER, filename)

        print(f"\nProcessing: {filename}")

        chunks = extract_pdf_chunks(pdf_path)

        print(f"Extracted {len(chunks)} chunks")

        for index, chunk in enumerate(chunks):
            chunk["id"] = f"{filename}_chunk_{index}"

        all_chunks.extend(chunks)

    if not all_chunks:
        print("No readable text found in the PDFs.")
        return

    print("\nGenerating embeddings and storing data...")

    for start in range(0, len(all_chunks), BATCH_SIZE):
        batch = all_chunks[start:start + BATCH_SIZE]

        texts = [item["text"] for item in batch]

        embeddings = model.encode(
            texts,
            show_progress_bar=False
        ).tolist()

        collection.upsert(
            ids=[item["id"] for item in batch],
            documents=texts,
            embeddings=embeddings,
            metadatas=[
                {
                    "source": item["source"],
                    "page": item["page"]
                }
                for item in batch
            ]
        )

        print(f"Stored {min(start + BATCH_SIZE, len(all_chunks))}/{len(all_chunks)} chunks")

    print("\nINGESTION COMPLETED!")
    print("Total chunks:", len(all_chunks))
    print("Database records:", collection.count())


if __name__ == "__main__":
    main()


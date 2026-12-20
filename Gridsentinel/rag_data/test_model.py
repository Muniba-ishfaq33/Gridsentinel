
from sentence_transformers import SentenceTransformer

print("Loading embedding model...")

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

print("Model loaded successfully!")

embedding = model.encode("A power distribution feeder has an overcurrent fault.")

print("Embedding generated successfully!")
print("Embedding dimensions:", len(embedding))

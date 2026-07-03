import json
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
BASE_DIR = Path(__file__).resolve().parent.parent
CHUNKS_FILE = BASE_DIR / "data" / "chunks" / "chunks.json"
CHROMA_DIR = BASE_DIR / "chroma_db"
COLLECTION_NAME = "grad_admissions_rag"
TOP_K = 5
print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")
print("Model loaded.")
client = chromadb.PersistentClient(path=str(CHROMA_DIR))
collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)
print("Collection count:", collection.count())
def load_chunks():
    with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
def build_vector_store():
    chunks = load_chunks()

    print(f"Loaded {len(chunks)} chunks")

    ids, docs, metadatas = [], [], []

    for chunk in chunks:
        ids.append(chunk["chunk_id"])
        docs.append(chunk["text"])

        metadatas.append({
            "doc_id": chunk["doc_id"],
            "topic": chunk["topic"],
            "chunk_index": chunk["chunk_index"],
            "source_url": chunk["source_url"],
            "description": chunk["description"]
        })

    print("Generating embeddings...")
    embeddings = model.encode(docs, show_progress_bar=True).tolist()

    print("Clearing old collection (safe retry)...")
    try:
        collection.delete(ids=ids)
    except:
        pass

    print("Storing in ChromaDB...")
    collection.add(
        ids=ids,
        documents=docs,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"Stored {len(ids)} chunks in ChromaDB")

def retrieve(query, k=TOP_K):
    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )

    return results

def print_results(query, k=TOP_K):
    print(collection.count())
    print("\n" + "=" * 80)
    print("QUERY:", query)
    print("=" * 80)

    results = retrieve(query, k)

    docs = results["documents"][0]
    metas = results["metadatas"][0]
    distances = results["distances"][0]

    for i in range(len(docs)):
        print(collection.count())
        print(f"\nRank #{i+1}")
        print("-" * 60)
        print(f"Distance: {distances[i]:.4f}")
        print(f"Doc ID: {metas[i]['doc_id']}")
        print(f"Topic: {metas[i]['topic']}")
        print(f"Source: {metas[i]['description']}")
        print("\nChunk:\n")
        print(docs[i][:800])
        print("-" * 60)

def run_retrieval_tests():
    test_queries = [
        "How should I write a strong statement of purpose?",
        "Should I contact professors before applying to a PhD?",
        "What funding opportunities are available for graduate students?"
    ]

    for q in test_queries:
        print(collection.count())
        # print_results(q)
if __name__ == "__main__":
    build_vector_store()
    run_retrieval_tests()
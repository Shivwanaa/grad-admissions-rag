import json
from pathlib import Path
import tiktoken
CHUNK_SIZE = 512
CHUNK_OVERLAP = 75
BASE_DIR = Path(__file__).resolve().parent.parent
CLEANED_DIR = BASE_DIR / "data" / "cleaned"
CHUNKS_DIR = BASE_DIR / "data" / "chunks"
SOURCES_PATH = BASE_DIR / "data" / "sources.json"
CHUNKS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_PATH = CHUNKS_DIR / "chunks.json"
tokenizer = tiktoken.get_encoding("cl100k_base")
def load_sources():
    with open(SOURCES_PATH, "r", encoding="utf-8") as f:
        docs = json.load(f)

    lookup = {}

    for doc in docs:
        lookup[doc["doc_id"]] = doc

    return lookup
def tokenize(text):
    return tokenizer.encode(text)
def detokenize(tokens):
    return tokenizer.decode(tokens)
def chunk_text(text):
    tokens = tokenize(text)

    chunks = []

    start = 0

    while start < len(tokens):

        end = start + CHUNK_SIZE

        chunk_tokens = tokens[start:end]

        chunk_text = detokenize(chunk_tokens)

        chunks.append(chunk_text)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks
def build_chunks():

    source_lookup = load_sources()

    all_chunks = []

    total_docs = 0

    for file_path in sorted(CLEANED_DIR.glob("*.txt")):

        doc_id = file_path.stem

        if doc_id not in source_lookup:
            continue

        text = file_path.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        text = text.strip()

        if not text:
            continue

        doc_chunks = chunk_text(text)

        for idx, chunk in enumerate(doc_chunks):

            chunk_record = {
                "chunk_id": f"{doc_id}_chunk_{idx}",
                "doc_id": doc_id,
                "chunk_index": idx,
                "topic": source_lookup[doc_id]["topic"],
                "source_url": source_lookup[doc_id]["source_url"],
                "description": source_lookup[doc_id]["description"],
                "text": chunk,
            }

            all_chunks.append(chunk_record)

        total_docs += 1

        print(
            f"{doc_id}: {len(doc_chunks)} chunks"
        )

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            all_chunks,
            f,
            indent=2,
            ensure_ascii=False,
        )

    print()
    print(f"Processed {total_docs} documents")
    print(f"Created {len(all_chunks)} chunks")
    print(f"Saved to {OUTPUT_PATH}")
if __name__ == "__main__":
    build_chunks()
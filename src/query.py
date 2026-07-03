import os
from dotenv import load_dotenv
from groq import Groq
import chromadb
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(
    "grad_admissions_rag",
    embedding_function=None
)
def retrieve(query, k=4):
    results = collection.query(
        query_texts=[query],
        n_results=k
    )

    chunks = results["documents"][0]
    sources = results.get("metadatas", [[]])[0]

    formatted_context = []
    source_list = []

    for i, chunk in enumerate(chunks):
        src = sources[i].get("source", "unknown") if sources else "unknown"
        formatted_context.append(f"[Source {i+1}: {src}]\n{chunk}")
        source_list.append(src)

    return "\n\n".join(formatted_context), list(set(source_list))


def ask(question):
    context, sources = retrieve(question)

    system_prompt = """
You are a strict retrieval-based assistant.

RULES:
- Answer ONLY using the provided context.
- If the answer is not in the context, say: "I don't have enough information in the provided documents."
- Do NOT use external knowledge.
- Always cite sources like [Source 1], [Source 2].
"""

    user_prompt = f"""
CONTEXT:
{context}

QUESTION:
{question}

Answer clearly and include source citations.
"""
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.2
    )
    return {
        "answer": response.choices[0].message.content,
        "sources": sources
    }
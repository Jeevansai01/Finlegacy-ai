from rag.embeddings import model
from rag.vector_store import collection


def search_knowledge(query, top_k=3):
    """
    Search the ChromaDB knowledge base for content
    relevant to the user's question.
    """

    query_embedding = model.encode([query])[0].tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    return results
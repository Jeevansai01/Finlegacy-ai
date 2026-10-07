from rag.retriever import search_knowledge
from ai.llm import ask_llm


def answer_question(question, top_k=3):
    results = search_knowledge(question, top_k)

    documents = results.get("documents", [[]])[0]

    if not documents:
        return "I don't know based on the provided context."

    context = "\n\n---\n\n".join(documents)

    prompt = f"""
You are FinLegacy AI, a financial legacy-code knowledge assistant.

Answer the user's question using ONLY the provided context.

Rules:
1. Do not use outside knowledge.
2. Do not invent information.
3. Give a clear and concise answer.
4. If the answer is not present in the context, say:
   "I don't know based on the provided context."

Context:
{context}

User Question:
{question}
"""

    return ask_llm(prompt)
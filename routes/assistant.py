from flask import Blueprint, request, render_template
from ai.rag import answer_question


assistant_bp = Blueprint("assistant", __name__)


@assistant_bp.route("/ask", methods=["POST"])
def ask_question():
    question = request.form.get("question", "").strip()

    if not question:
        return render_template(
            "index.html",
            answer="Please enter a question."
        )

    answer = answer_question(question)

    return render_template(
        "index.html",
        answer=answer
    )
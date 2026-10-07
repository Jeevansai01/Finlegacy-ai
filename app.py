from flask import Flask, render_template

from routes.documents import documents_bp
from routes.assistant import assistant_bp
from rag.vector_store import collection


app = Flask(__name__)

app.secret_key = "finlegacy-development-key"

app.register_blueprint(documents_bp)
app.register_blueprint(assistant_bp)


@app.route("/")
def home():

    records = collection.get()

    sources = records.get("metadatas", [])

    document_count = len(
        set(
            metadata.get("source")
            for metadata in sources
            if metadata and metadata.get("source")
        )
    )

    return render_template(
        "index.html",
        document_count=document_count
    )


if __name__ == "__main__":
    app.run(debug=True)
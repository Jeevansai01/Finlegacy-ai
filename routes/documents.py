from pathlib import Path

from flask import Blueprint, request, redirect, url_for, flash
from werkzeug.utils import secure_filename

from rag.loader import load_pdf, load_docx, load_text
from rag.chunker import chunk_text
from rag.embeddings import create_embeddings
from rag.vector_store import add_documents


documents_bp = Blueprint("documents", __name__)

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_FOLDER = BASE_DIR / "data" / "documents"

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def load_document(file_path):
    extension = file_path.suffix.lower()

    if extension == ".pdf":
        return load_pdf(file_path)

    elif extension == ".docx":
        return load_docx(file_path)

    elif extension == ".txt":
        return load_text(file_path)

    return ""


@documents_bp.route("/upload", methods=["POST"])
def upload_document():

    if "document" not in request.files:
        flash("No file selected.")
        return redirect(url_for("home"))

    file = request.files["document"]

    if file.filename == "":
        flash("No file selected.")
        return redirect(url_for("home"))

    if not allowed_file(file.filename):
        flash("Only PDF, DOCX, and TXT files are allowed.")
        return redirect(url_for("home"))

    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

    filename = secure_filename(file.filename)
    file_path = UPLOAD_FOLDER / filename

    # Save uploaded file
    file.save(file_path)

    try:
        # 1. Load document
        text = load_document(file_path)

        if not text.strip():
            flash(
                f"File uploaded, but no readable text was found: {filename}"
            )
            return redirect(url_for("home"))

        # 2. Chunk document
        chunks = chunk_text(text)

        # 3. Create embeddings
        embeddings = create_embeddings(chunks)

        # 4. Create metadata
        metadata = [
            {
                "source": filename,
                "type": file_path.suffix.lower().replace(".", "")
            }
            for _ in chunks
        ]

        # 5. Store in ChromaDB
        stored_count = add_documents(
            chunks,
            embeddings,
            metadata
        )

        flash(
            f"File uploaded and indexed successfully: "
            f"{filename} ({stored_count} chunk(s))"
        )

    except Exception as error:
        print("\n========== DOCUMENT INDEXING ERROR ==========")
        print(f"Type: {type(error).__name__}")
        print(f"Error: {error}")
        print("=============================================\n")

        flash(
            f"File uploaded, but indexing failed: {error}"
        )

    return redirect(url_for("home"))
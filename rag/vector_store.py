
import json
from pathlib import Path
from functools import lru_cache

import faiss
import numpy as np

from sentence_transformers import SentenceTransformer
from rag.document_loader import load_documents


PROJECT_ROOT = Path(__file__).resolve().parents[1]

KNOWLEDGE_BASE = PROJECT_ROOT / "knowledge_base"

MODEL_NAME = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embedding_model():
    """
    Load the embedding model once and reuse it.

    Loading the model repeatedly is expensive and unnecessary.
    """

    return SentenceTransformer(MODEL_NAME)


def build_vector_store(category="option_chain"):
    """
    Load documents belonging to one knowledge category,
    generate embeddings and build a persistent FAISS index.

    Rebuilding the index incorporates newly added documents.
    """

    documents_folder = (
        KNOWLEDGE_BASE / "documents" / category
    )

    index_folder = (
        KNOWLEDGE_BASE / "vector_store" / category
    )

    documents = load_documents(documents_folder)

    if not documents:
        raise ValueError("No usable documents found.")

    texts = [document["text"] for document in documents]

    print("\nLoading embedding model...")
    model = get_embedding_model()

    print("Generating embeddings...")

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    # FAISS expects numerical vectors in float32 format.
    embeddings = np.asarray(embeddings, dtype="float32")

    dimension = embeddings.shape[1]

    # Since embeddings are normalized, inner product
    # can be used to calculate cosine similarity.
    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    index_folder.mkdir(parents=True, exist_ok=True)

    # Persist the searchable vectors.
    faiss.write_index(
        index,
        str(index_folder / "index.faiss")
    )

    # Save the corresponding text and source metadata.
    metadata = {
        "model": MODEL_NAME,
        "documents": documents
    }

    with open(
        index_folder / "metadata.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metadata,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("\nVector store created successfully.")
    print("Category:", category)
    print("Embedding dimensions:", dimension)
    print("Total indexed chunks:", index.ntotal)
    print("Location:", index_folder)


if __name__ == "__main__":

    build_vector_store("option_chain")


import json
import re

import faiss
import numpy as np

from rag.vector_store import (
    KNOWLEDGE_BASE,
    MODEL_NAME,
    get_embedding_model
)


def extract_scenario_number(query):
    """
    Identify an explicit scenario number in the user's query.

    Returns None when the query refers to a general concept
    rather than a numbered AOC scenario.
    """

    match = re.search(
        r"\bscenario\s+([1-9])\b",
        query,
        re.IGNORECASE
    )

    return int(match.group(1)) if match else None


def retrieve_knowledge(
    query,
    category="option_chain",
    top_k=3
):
    """
    Retrieve relevant knowledge using semantic similarity
    along with exact scenario matching when applicable.
    """

    if not query.strip():
        raise ValueError("Retrieval query cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be positive.")

    index_folder = (
        KNOWLEDGE_BASE / "vector_store" / category
    )

    index_file = index_folder / "index.faiss"
    metadata_file = index_folder / "metadata.json"

    if not index_file.exists() or not metadata_file.exists():
        raise FileNotFoundError(
            "Vector store is missing. Build the index first."
        )

    index = faiss.read_index(str(index_file))

    with open(metadata_file, encoding="utf-8") as file:
        metadata = json.load(file)

    documents = metadata["documents"]

    if metadata["model"] != MODEL_NAME:
        raise ValueError(
            "Embedding model changed. Rebuild index."
        )

    if index.ntotal != len(documents):
        raise ValueError(
            "Index and metadata do not match."
        )

    if index.ntotal == 0:
        return []

    model = get_embedding_model()

    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    )

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    scenario = extract_scenario_number(query)

    # For numbered scenarios, search the entire small index
    # so exact matches are not missed at lower semantic ranks.
    search_count = (
        index.ntotal
        if scenario is not None
        else min(top_k, index.ntotal)
    )

    scores, indices = index.search(
        query_embedding,
        search_count
    )

    results = []

    for score, doc_index in zip(scores[0], indices[0]):

        if doc_index < 0:
            continue

        document = documents[int(doc_index)].copy()

        document["similarity_score"] = round(
            float(score), 4
        )

        results.append(document)

    if scenario is not None:

        # Exact matching avoids confusing Scenario 6
        # with Scenario 1, Scenario 7 and so on.
        pattern = rf"\bscenario\s+{scenario}\b"

        heading_pattern = (
            rf"^\s*#{{1,6}}\s+Scenario\s+{scenario}\b"
        )

        exact_matches = [
            result for result in results
            if re.search(
                pattern,
                result["text"],
                re.IGNORECASE
            )
        ]

        # Prefer dedicated scenario sections over incidental
        # mentions elsewhere in the document.
        exact_matches.sort(
            key=lambda item: (
                bool(re.match(
                    heading_pattern,
                    item["text"],
                    re.IGNORECASE
                )),
                item["similarity_score"]
            ),
            reverse=True
        )

        # Do not return unrelated rules if the requested
        # scenario is not present in the knowledge base.
        return exact_matches[:top_k]

    return results[:top_k]


if __name__ == "__main__":

    query = input("\nEnter your AOC question: ")

    results = retrieve_knowledge(
        query,
        category="option_chain",
        top_k=3
    )

    if not results:
        print("No matching scenario knowledge found.")

    for number, result in enumerate(results, start=1):

        print("\n" + "=" * 60)

        print("Result:", number)
        print("Source:", result["source"])
        print("Page:", result["page"])
        print("Similarity:", result["similarity_score"])

        print("\nRetrieved Knowledge:\n")
        print(result["text"])

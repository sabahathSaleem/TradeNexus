
import re
from pathlib import Path

from pypdf import PdfReader


def split_into_chunks(text, chunk_size=120, overlap=25):
    """
    Split general document text into overlapping chunks
    while retaining some context from the previous chunk.
    """

    if chunk_size <= 0 or not 0 <= overlap < chunk_size:
        raise ValueError("Invalid chunk size or overlap.")

    words = text.split()
    chunks = []

    step = chunk_size - overlap

    for start in range(0, len(words), step):

        chunk = " ".join(words[start:start + chunk_size])

        if chunk.strip():
            chunks.append(chunk)

        if start + chunk_size >= len(words):
            break

    return chunks


def split_markdown_sections(text):
    """
    Split Markdown documents based on their headings.

    Each scenario is kept together instead of mixing
    multiple unrelated scenarios into the same chunk.
    """

    # Restore scenario heading boundaries if formatting
    # was lost while copying the reference document.
    text = re.sub(
        r"[ \t]+(?=##[ \t]+Scenario[ \t]+\d+\b)",
        "\n",
        text,
        flags=re.IGNORECASE
    )

    sections = re.split(
        r"(?m)(?=^#{1,6}[ \t]+)",
        text
    )

    chunks = []

    for section in sections:

        section = section.strip()

        if not section:
            continue

        # Preserve the complete section when it is small.
        if len(section.split()) <= 120:

            chunks.append(section)

        else:

            lines = section.splitlines()

            if len(lines) == 1:
                chunks.extend(split_into_chunks(section))
                continue

            heading = lines[0]
            body = "\n".join(lines[1:])

            # Preserve the heading in every sub-chunk
            # so its original scenario remains identifiable.
            for chunk in split_into_chunks(body):

                chunks.append(
                    heading + "\n" + chunk
                )

    return chunks


def load_documents(folder):
    """
    Read supported documents and create searchable chunks.

    Markdown uses section-aware chunking, while PDFs
    and text files use overlapping word-based chunks.
    """

    folder = Path(folder)

    if not folder.is_dir():
        raise FileNotFoundError(f"Folder not found: {folder}")

    documents = []

    for file_path in sorted(folder.rglob("*")):

        if not file_path.is_file():
            continue

        extension = file_path.suffix.lower()

        pages = []

        if extension == ".pdf":

            reader = PdfReader(file_path)

            for page_number, page in enumerate(
                reader.pages, start=1
            ):

                text = page.extract_text(
                    extraction_mode="layout"
                )

                pages.append((page_number, text or ""))

        elif extension in [".md", ".txt"]:

            text = file_path.read_text(encoding="utf-8-sig")
            pages.append((None, text))

        else:

            print(
                f"Skipping unsupported file: {file_path.name}"
            )

            continue

        print(f"Processing: {file_path.name}")

        for page_number, text in pages:

            if not text.strip():
                continue

            # Choose the chunking strategy according
            # to the type of document being processed.
            if extension == ".md":

                chunks = split_markdown_sections(text)

            else:

                chunks = split_into_chunks(text)

            for chunk_number, chunk in enumerate(
                chunks, start=1
            ):

                documents.append({
                    "source": file_path.relative_to(folder).as_posix(),
                    "page": page_number,
                    "chunk_number": chunk_number,
                    "text": chunk
                })

        print(f"Completed: {file_path.name}")

    return documents


if __name__ == "__main__":

    folder = (
        Path(__file__).resolve().parents[1]
        / "knowledge_base"
        / "documents"
        / "option_chain"
    )

    print("Running file:", Path(__file__).resolve())

    documents = load_documents(folder)

    print("\nTotal chunks:", len(documents))

    # Test Markdown chunks separately to confirm that
    # every scenario is being preserved as its own section.
    for doc in documents:

        if doc["source"] == "aoc_scenario_reference.md":

            print("\n" + "=" * 60)

            print("Chunk Number:", doc["chunk_number"])

            print(doc["text"])

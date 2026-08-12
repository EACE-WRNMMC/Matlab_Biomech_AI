from pathlib import Path

from llama_index.core import (
    StorageContext,
    load_index_from_storage,
    Settings,
)

from llama_index.embeddings.ollama import OllamaEmbedding


# --------------------------------------------------
# Configuration
# --------------------------------------------------

INDEX_DIR = Path(
    "./matlab_index"
)

OLLAMA_URL = (
    "http://localhost:11434"
)

EMBED_MODEL = (
    "nomic-embed-text"
)


# --------------------------------------------------
# Configure embedding model
# --------------------------------------------------

print("Configuring local embedding model...")

Settings.embed_model = OllamaEmbedding(
    model_name=EMBED_MODEL,
    base_url=OLLAMA_URL
)


# --------------------------------------------------
# Load index
# --------------------------------------------------

print("Loading index...")

storage_context = StorageContext.from_defaults(
    persist_dir=str(INDEX_DIR)
)

index = load_index_from_storage(
    storage_context
)


# --------------------------------------------------
# Inspect documents
# --------------------------------------------------

docs = index.docstore.docs

print(
    f"\nTotal indexed documents: {len(docs)}"
)


folders = {}


for doc_id, doc in docs.items():

    file_path = doc.metadata.get(
        "file",
        "unknown"
    )

    folder = str(
        Path(file_path).parent
    )

    folders[folder] = folders.get(
        folder,
        0
    ) + 1


print("\nFolders represented:\n")


for folder, count in sorted(
    folders.items(),
    key=lambda x: x[1],
    reverse=True
):

    print(
        f"{count:4d}  {folder}"
    )

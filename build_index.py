from pathlib import Path

from llama_index.core import (
    VectorStoreIndex,
    Settings,
)

from llama_index.embeddings.ollama import OllamaEmbedding

from matlab_loader import load_matlab_repository


# --------------------------------------------------
# Configuration
# --------------------------------------------------

MATLAB_REPO = Path(
    "/home/sparky/MatlabRepo"
)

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

print("Configuring embedding model...")

Settings.embed_model = OllamaEmbedding(
    model_name=EMBED_MODEL,
    base_url=OLLAMA_URL
)


# --------------------------------------------------
# Load MATLAB repository
# --------------------------------------------------

print(
    f"Scanning MATLAB repository:\n{MATLAB_REPO}"
)

documents = load_matlab_repository(
    MATLAB_REPO
)


print(
    f"Loaded {len(documents)} MATLAB functions"
)


if len(documents) == 0:
    raise RuntimeError(
        "No MATLAB functions found. Check MATLAB_REPO path."
    )


# --------------------------------------------------
# Build index
# --------------------------------------------------

print(
    "Building LlamaIndex vector index..."
)

index = VectorStoreIndex.from_documents(
    documents
)


# --------------------------------------------------
# Persist index
# --------------------------------------------------

print(
    f"Saving index to {INDEX_DIR}"
)

index.storage_context.persist(
    persist_dir=str(INDEX_DIR)
)


print(
    "\nIndex creation complete."
)

print(
    f"Stored {len(documents)} MATLAB functions."
)

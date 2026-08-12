from pathlib import Path

from llama_index.core import (
    StorageContext,
    load_index_from_storage,
    Settings,
)

from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.llms.ollama import Ollama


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

LLM_MODEL = (
    "qwen-matlab"
)


# --------------------------------------------------
# Configure models
# --------------------------------------------------

print("Loading models...")

Settings.embed_model = OllamaEmbedding(
    model_name=EMBED_MODEL,
    base_url=OLLAMA_URL
)

Settings.llm = Ollama(
    model=LLM_MODEL,
    base_url=OLLAMA_URL,
    request_timeout=300
)


# --------------------------------------------------
# Load existing index
# --------------------------------------------------

print("Loading MATLAB index...")

storage_context = StorageContext.from_defaults(
    persist_dir=str(INDEX_DIR)
)

index = load_index_from_storage(
    storage_context
)


# --------------------------------------------------
# Query engine
# --------------------------------------------------

query_engine = index.as_query_engine(
    similarity_top_k=10
)


# --------------------------------------------------
# Interactive loop
# --------------------------------------------------

print("\nMATLAB assistant ready.")
print("Type 'exit' to quit.\n")


while True:

    question = input(
        "MATLAB question: "
    )

    if question.lower() == "exit":
        break

    response = query_engine.query(
        question
    )

    print("\nAnswer:")
    print(response)

    print("\n" + "-" * 80 + "\n")

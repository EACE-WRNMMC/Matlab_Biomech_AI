from pathlib import Path
from llama_index.core import Document


def extract_functions(file_path):
    """
    Extract MATLAB functions from a .m file.
    """

    text = file_path.read_text(
        encoding="utf-8",
        errors="ignore"
    )

    documents = []

    # Simple first pass:
    # split on MATLAB function declarations
    parts = text.split("\nfunction")

    for i, part in enumerate(parts):

        if i == 0:
            continue

        function_text = "function" + part

        # First line contains signature
        first_line = function_text.splitlines()[0]

        name = first_line.strip()

        documents.append(
            Document(
                text=f"""
MATLAB Function

Signature:
{name}

File:
{file_path}

Source:

{function_text}
""",
                metadata={
                    "file": str(file_path),
                    "signature": name
                }
            )
        )

    return documents


def load_matlab_repository(root):

    root = Path(root)

    documents = []

    for file in root.rglob("*.m"):

        docs = extract_functions(file)

        documents.extend(docs)

    return documents

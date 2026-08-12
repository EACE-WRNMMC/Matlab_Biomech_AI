"""
Expert Engineering Knowledge Manager

Stores and retrieves engineering knowledge learned from expert engineers.

Important distinction:

    OpenSim documentation
        = authoritative/general technical knowledge

    Expert engineering knowledge
        = engineering conventions and decisions supplied by the expert

    Project examples
        = examples of implementation, not automatically general rules

The knowledge manager deliberately preserves provenance and the
"generalizable" flag so project-specific decisions are not accidentally
promoted into universal engineering rules.
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


# ============================================================================
# PATHS
# ============================================================================

BASE = Path(__file__).resolve().parent.parent

KNOWLEDGE = BASE / "knowledge"

EXPERT_DIR = KNOWLEDGE / "expert"

EXPERT_FILE = EXPERT_DIR / "expert_knowledge.json"


# ============================================================================
# HELPERS
# ============================================================================

def normalize(text: str) -> str:
    """Normalize text for matching."""

    text = str(text).lower()

    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text,
    )

    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text.strip()


def tokenize(text: str) -> List[str]:
    """Return useful search tokens."""

    stopwords = {
        "the",
        "a",
        "an",
        "and",
        "or",
        "of",
        "to",
        "for",
        "in",
        "on",
        "with",
        "is",
        "are",
        "be",
        "should",
        "how",
        "what",
        "which",
        "can",
        "do",
        "does",
    }

    return [
        token
        for token in normalize(text).split()
        if token not in stopwords
    ]


# ============================================================================
# KNOWLEDGE STORE
# ============================================================================

class ExpertKnowledgeStore:
    """
    Persistent store for expert engineering knowledge.
    """

    def __init__(
        self,
        path: Optional[Path] = None,
    ):
        self.path = (
            path
            if path is not None
            else EXPERT_FILE
        )

        self.data = self.load()

    # ========================================================================
    # LOAD
    # ========================================================================

    def load(self) -> Dict[str, Any]:
        """Load the expert knowledge database."""

        if not self.path.exists():
            return {
                "description": (
                    "Engineering knowledge supplied by expert engineers."
                ),
                "documents": [],
            }

        try:

            with open(
                self.path,
                "r",
                encoding="utf-8",
            ) as f:

                data = json.load(f)

            if not isinstance(
                data,
                dict,
            ):
                raise ValueError(
                    "Expert knowledge file must contain a JSON object."
                )

            data.setdefault(
                "description",
                "Engineering knowledge supplied by expert engineers.",
            )

            data.setdefault(
                "documents",
                [],
            )

            return data

        except (
            OSError,
            json.JSONDecodeError,
            ValueError,
        ):

            return {
                "description": (
                    "Engineering knowledge supplied by expert engineers."
                ),
                "documents": [],
            }

    # ========================================================================
    # SAVE
    # ========================================================================

    def save(self) -> None:
        """Persist the knowledge database."""

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with open(
            self.path,
            "w",
            encoding="utf-8",
        ) as f:

            json.dump(
                self.data,
                f,
                indent=2,
                ensure_ascii=False,
            )

    # ========================================================================
    # ADD KNOWLEDGE
    # ========================================================================

    def add(
        self,
        concept: str,
        question: str,
        answer: str,
        generalizable: bool = True,
        source: str = "expert_engineer",
        project: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Add an expert engineering answer.

        Parameters
        ----------
        concept:
            Main engineering concept.

        question:
            Question that generated the expert answer.

        answer:
            Expert's engineering answer.

        generalizable:
            True if the engineer believes this applies to future projects.

        source:
            Provenance identifier.

        project:
            Optional project name when the answer is project-specific.

        tags:
            Optional searchable tags.
        """

        concept = concept.strip()
        question = question.strip()
        answer = answer.strip()

        if not concept:
            raise ValueError(
                "Concept cannot be empty."
            )

        if not question:
            raise ValueError(
                "Question cannot be empty."
            )

        if not answer:
            raise ValueError(
                "Answer cannot be empty."
            )

        documents = self.data.setdefault(
            "documents",
            [],
        )

        next_number = len(
            documents
        ) + 1

        document_id = (
            "expert:"
            + normalize(concept).replace(
                " ",
                "_",
            )
            + ":"
            + str(next_number)
        )

        document = {
            "id": document_id,
            "title": (
                f"Expert guidance: {concept}"
            ),
            "concept": concept,
            "question": question,
            "description": answer,
            "answer": answer,
            "generalizable": bool(
                generalizable
            ),
            "source": source,
            "project": project,
            "tags": tags or [],
            "created_at": datetime.now(
                timezone.utc
            ).isoformat(),
        }

        documents.append(
            document
        )

        self.save()

        return document

    # ========================================================================
    # SEARCH
    # ========================================================================

    def search(
        self,
        query: str,
        limit: int = 10,
        generalizable_only: bool = False,
    ) -> List[Dict[str, Any]]:
        """
        Search expert knowledge using lightweight lexical matching.

        This is intentionally simple. Semantic retrieval can be layered on
        later without changing the knowledge schema.
        """

        query_tokens = set(
            tokenize(query)
        )

        if not query_tokens:
            return []

        results = []

        for document in self.data.get(
            "documents",
            [],
        ):

            if not isinstance(
                document,
                dict,
            ):
                continue

            if (
                generalizable_only
                and not document.get(
                    "generalizable",
                    False,
                )
            ):
                continue

            searchable = " ".join(
                [
                    str(
                        document.get(
                            "concept",
                            "",
                        )
                    ),
                    str(
                        document.get(
                            "question",
                            "",
                        )
                    ),
                    str(
                        document.get(
                            "description",
                            "",
                        )
                    ),
                    str(
                        document.get(
                            "answer",
                            "",
                        )
                    ),
                    " ".join(
                        str(x)
                        for x in document.get(
                            "tags",
                            [],
                        )
                    ),
                ]
            )

            document_tokens = set(
                tokenize(searchable)
            )

            overlap = (
                query_tokens
                & document_tokens
            )

            if not overlap:
                continue

            lexical_score = (
                len(overlap)
                / len(query_tokens)
            )

            # Concept match is stronger than a generic text match.
            concept = normalize(
                document.get(
                    "concept",
                    "",
                )
            )

            query_normalized = normalize(
                query
            )

            if (
                concept
                and concept in query_normalized
            ):
                lexical_score += 0.20

            # Generalizable knowledge gets a small retrieval preference,
            # but project-specific knowledge remains searchable.
            if document.get(
                "generalizable",
                False,
            ):
                lexical_score += 0.05

            results.append(
                {
                    "score": round(
                        min(
                            lexical_score,
                            1.0,
                        ),
                        4,
                    ),
                    "source": (
                        "expert_engineer"
                    ),
                    "generalizable": document.get(
                        "generalizable",
                        False,
                    ),
                    "document": document,
                }
            )

        results.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        return results[:limit]

    # ========================================================================
    # GET
    # ========================================================================

    def get(
        self,
        document_id: str,
    ) -> Optional[Dict[str, Any]]:
        """Retrieve one knowledge document by ID."""

        for document in self.data.get(
            "documents",
            [],
        ):

            if (
                document.get("id")
                == document_id
            ):
                return document

        return None

    # ========================================================================
    # LIST
    # ========================================================================

    def list(
        self,
        generalizable_only: bool = False,
    ) -> List[Dict[str, Any]]:
        """List stored knowledge."""

        documents = self.data.get(
            "documents",
            [],
        )

        if not generalizable_only:
            return documents

        return [
            document
            for document in documents
            if document.get(
                "generalizable",
                False,
            )
        ]

    # ========================================================================
    # DELETE
    # ========================================================================

    def delete(
        self,
        document_id: str,
    ) -> bool:
        """
        Delete a knowledge entry.

        Returns True if something was deleted.
        """

        documents = self.data.get(
            "documents",
            [],
        )

        original_length = len(
            documents
        )

        self.data["documents"] = [
            document
            for document in documents
            if document.get("id")
            != document_id
        ]

        deleted = (
            len(
                self.data["documents"]
            )
            != original_length
        )

        if deleted:
            self.save()

        return deleted

    # ========================================================================
    # SUMMARY
    # ========================================================================

    def summary(self) -> Dict[str, Any]:
        """Return database statistics."""

        documents = self.data.get(
            "documents",
            [],
        )

        generalizable = [
            document
            for document in documents
            if document.get(
                "generalizable",
                False,
            )
        ]

        project_specific = [
            document
            for document in documents
            if not document.get(
                "generalizable",
                False,
            )
        ]

        return {
            "file": str(
                self.path
            ),
            "total_documents": len(
                documents
            ),
            "generalizable_documents": len(
                generalizable
            ),
            "project_specific_documents": len(
                project_specific
            ),
        }


# ============================================================================
# KNOWLEDGE AGENT INTEGRATION
# ============================================================================

def add_expert_answer(
    concept: str,
    question: str,
    answer: str,
    generalizable: bool = True,
    project: Optional[str] = None,
    tags: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Convenience function used by other agent modules.
    """

    store = ExpertKnowledgeStore()

    return store.add(
        concept=concept,
        question=question,
        answer=answer,
        generalizable=generalizable,
        project=project,
        tags=tags,
    )


def search_expert_knowledge(
    query: str,
    limit: int = 10,
    generalizable_only: bool = False,
) -> List[Dict[str, Any]]:
    """
    Convenience search function.
    """

    store = ExpertKnowledgeStore()

    return store.search(
        query=query,
        limit=limit,
        generalizable_only=generalizable_only,
    )


# ============================================================================
# CLI
# ============================================================================

def command_add(args: argparse.Namespace) -> None:

    store = ExpertKnowledgeStore()

    document = store.add(
        concept=args.concept,
        question=args.question,
        answer=args.answer,
        generalizable=not args.project_specific,
        project=args.project,
        tags=args.tags,
    )

    print(
        json.dumps(
            {
                "status": "knowledge_added",
                "document": document,
            },
            indent=2,
        )
    )


def command_search(args: argparse.Namespace) -> None:

    store = ExpertKnowledgeStore()

    results = store.search(
        query=args.query,
        limit=args.limit,
        generalizable_only=args.generalizable_only,
    )

    print(
        json.dumps(
            {
                "status": "search_complete",
                "query": args.query,
                "results": results,
            },
            indent=2,
            default=str,
        )
    )


def command_list(args: argparse.Namespace) -> None:

    store = ExpertKnowledgeStore()

    documents = store.list(
        generalizable_only=args.generalizable_only
    )

    print(
        json.dumps(
            {
                "status": "list_complete",
                "documents": documents,
            },
            indent=2,
            default=str,
        )
    )


def command_get(args: argparse.Namespace) -> None:

    store = ExpertKnowledgeStore()

    document = store.get(
        args.id
    )

    if document is None:

        print(
            json.dumps(
                {
                    "status": "not_found",
                    "id": args.id,
                },
                indent=2,
            )
        )

        return

    print(
        json.dumps(
            {
                "status": "found",
                "document": document,
            },
            indent=2,
        )
    )


def command_delete(args: argparse.Namespace) -> None:

    store = ExpertKnowledgeStore()

    deleted = store.delete(
        args.id
    )

    print(
        json.dumps(
            {
                "status": (
                    "deleted"
                    if deleted
                    else "not_found"
                ),
                "id": args.id,
            },
            indent=2,
        )
    )


def command_summary(args: argparse.Namespace) -> None:

    store = ExpertKnowledgeStore()

    print(
        json.dumps(
            store.summary(),
            indent=2,
        )
    )


def build_parser() -> argparse.ArgumentParser:

    parser = argparse.ArgumentParser(
        description=(
            "Manage expert OpenSim engineering knowledge."
        )
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    # ------------------------------------------------------------------------
    # ADD
    # ------------------------------------------------------------------------

    add_parser = subparsers.add_parser(
        "add",
        help="Add expert engineering knowledge.",
    )

    add_parser.add_argument(
        "--concept",
        required=True,
        help="Engineering concept.",
    )

    add_parser.add_argument(
        "--question",
        required=True,
        help="Question that was answered.",
    )

    add_parser.add_argument(
        "--answer",
        required=True,
        help="Expert engineering answer.",
    )

    add_parser.add_argument(
        "--project",
        default=None,
        help="Optional project name.",
    )

    add_parser.add_argument(
        "--project-specific",
        action="store_true",
        help=(
            "Mark this knowledge as project-specific rather than "
            "generalizable."
        ),
    )

    add_parser.add_argument(
        "--tags",
        nargs="*",
        default=[],
        help="Optional searchable tags.",
    )

    add_parser.set_defaults(
        function=command_add
    )

    # ------------------------------------------------------------------------
    # SEARCH
    # ------------------------------------------------------------------------

    search_parser = subparsers.add_parser(
        "search",
        help="Search expert knowledge.",
    )

    search_parser.add_argument(
        "query",
        help="Search query.",
    )

    search_parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Maximum number of results.",
    )

    search_parser.add_argument(
        "--generalizable-only",
        action="store_true",
        help=(
            "Only return knowledge marked as generalizable."
        ),
    )

    search_parser.set_defaults(
        function=command_search
    )

    # ------------------------------------------------------------------------
    # LIST
    # ------------------------------------------------------------------------

    list_parser = subparsers.add_parser(
        "list",
        help="List expert knowledge.",
    )

    list_parser.add_argument(
        "--generalizable-only",
        action="store_true",
    )

    list_parser.set_defaults(
        function=command_list
    )

    # ------------------------------------------------------------------------
    # GET
    # ------------------------------------------------------------------------

    get_parser = subparsers.add_parser(
        "get",
        help="Get one knowledge entry.",
    )

    get_parser.add_argument(
        "id",
        help="Knowledge document ID.",
    )

    get_parser.set_defaults(
        function=command_get
    )

    # ------------------------------------------------------------------------
    # DELETE
    # ------------------------------------------------------------------------

    delete_parser = subparsers.add_parser(
        "delete",
        help="Delete one knowledge entry.",
    )

    delete_parser.add_argument(
        "id",
        help="Knowledge document ID.",
    )

    delete_parser.set_defaults(
        function=command_delete
    )

    # ------------------------------------------------------------------------
    # SUMMARY
    # ------------------------------------------------------------------------

    summary_parser = subparsers.add_parser(
        "summary",
        help="Show knowledge database summary.",
    )

    summary_parser.set_defaults(
        function=command_summary
    )

    return parser


# ============================================================================
# MAIN
# ============================================================================

def main() -> None:

    parser = build_parser()

    args = parser.parse_args()

    args.function(args)


if __name__ == "__main__":
    main()

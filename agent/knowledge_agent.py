"""
knowledge_agent.py

General OpenSim engineering knowledge agent.

Purpose
-------
This agent is intended to provide generalizable OpenSim/MATLAB biomechanics
knowledge for developing NEW projects.

Knowledge sources:
    1. OpenSim documentation / curated OpenSim knowledge
    2. Generalizable expert-engineer knowledge
    3. Project-specific expert knowledge, when explicitly requested

Important design principle
--------------------------
Project-specific code is evidence and an example of implementation style.
It is NOT treated as the definition of how OpenSim should generally be used.

The agent should prefer:
    OpenSim documentation
    > generalizable expert knowledge
    > project-specific examples

When the available knowledge is insufficient, the agent should identify the
knowledge gap and ask the expert engineer a concrete question rather than
inventing an implementation.

CLI examples
------------

Direct question:

    python -m agent.knowledge_agent \
        "How should external loads be represented in OpenSim?"

Explicit ask command:

    python -m agent.knowledge_agent ask \
        "How should external loads be represented in OpenSim?"

Summary:

    python -m agent.knowledge_agent summary

Search expert knowledge:

    python -m agent.knowledge_agent expert-search \
        "force plate assignment"

Search only generalizable expert knowledge:

    python -m agent.knowledge_agent expert-search \
        "force plate assignment" \
        --generalizable-only
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple


# ---------------------------------------------------------------------------
# PATHS
# ---------------------------------------------------------------------------

BASE = Path(__file__).resolve().parent.parent

KNOWLEDGE = BASE / "knowledge"

OPENSim_KNOWLEDGE = KNOWLEDGE / "opensim"
OPENSim_CORE = OPENSim_KNOWLEDGE / "core_workflows.json"

EXPERT_KNOWLEDGE = (
    KNOWLEDGE
    / "expert"
    / "expert_knowledge.json"
)

# Backwards-compatible locations that may exist in the project.
LEGACY_OPENSim_KNOWLEDGE = (
    BASE
    / "matlab_knowledge"
    / "opensim"
)

LEGACY_CORE_FILES = [
    LEGACY_OPENSim_KNOWLEDGE / "core_workflows.json",
    KNOWLEDGE / "opensim" / "core_workflows.json",
]


# ---------------------------------------------------------------------------
# JSON HELPERS
# ---------------------------------------------------------------------------

def load_json(path: Path) -> Any:
    """Load JSON if it exists, otherwise return an empty structure."""

    if not path.exists():
        return {}

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return {}


def save_json(path: Path, data: Any) -> None:
    """Save JSON, creating parent directories when necessary."""

    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(
            data,
            f,
            indent=2,
            ensure_ascii=False,
        )


# ---------------------------------------------------------------------------
# TEXT HELPERS
# ---------------------------------------------------------------------------

STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "be",
    "by",
    "can",
    "do",
    "for",
    "from",
    "how",
    "i",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "should",
    "that",
    "the",
    "this",
    "to",
    "use",
    "what",
    "when",
    "where",
    "which",
    "with",
    "would",
}


def normalize_text(text: Any) -> str:
    """Normalize arbitrary text into searchable lowercase text."""

    if text is None:
        return ""

    text = str(text)

    text = text.lower()

    text = re.sub(
        r"[^a-z0-9_]+",
        " ",
        text,
    )

    return re.sub(
        r"\s+",
        " ",
        text,
    ).strip()


def tokenize(text: str) -> List[str]:
    """Tokenize text while removing common stopwords."""

    normalized = normalize_text(text)

    return [
        token
        for token in normalized.split()
        if token not in STOPWORDS
        and len(token) > 1
    ]


def token_set(text: str) -> set[str]:
    return set(tokenize(text))


def lexical_score(
    query: str,
    document_text: str,
) -> float:
    """
    Calculate a simple, deterministic lexical relevance score.

    This intentionally does not pretend to be semantic understanding.
    Semantic/document knowledge can be added later without changing the
    knowledge-agent API.
    """

    query_tokens = token_set(query)
    document_tokens = token_set(document_text)

    if not query_tokens or not document_tokens:
        return 0.0

    overlap = query_tokens.intersection(
        document_tokens
    )

    return len(overlap) / len(query_tokens)


def phrase_score(
    query: str,
    document_text: str,
) -> float:
    """
    Give a small bonus when meaningful multi-word phrases occur.
    """

    q = normalize_text(query)
    d = normalize_text(document_text)

    if not q or not d:
        return 0.0

    query_tokens = tokenize(q)

    if len(query_tokens) < 2:
        return 0.0

    phrases = []

    for i in range(len(query_tokens) - 1):
        phrases.append(
            f"{query_tokens[i]} {query_tokens[i + 1]}"
        )

    matches = sum(
        1
        for phrase in phrases
        if phrase in d
    )

    if not phrases:
        return 0.0

    return matches / len(phrases)


# ---------------------------------------------------------------------------
# KNOWLEDGE LOADING
# ---------------------------------------------------------------------------

def find_opensim_knowledge_file() -> Optional[Path]:
    """
    Locate the OpenSim knowledge file.

    The current preferred location is:

        knowledge/opensim/core_workflows.json

    Several legacy locations are supported so the agent can be upgraded
    without immediately breaking an existing knowledge base.
    """

    candidates = [
        OPENSim_CORE,
        *LEGACY_CORE_FILES,
    ]

    for path in candidates:
        if path.exists():
            return path

    return None


def load_opensim_documents() -> List[Dict[str, Any]]:
    """
    Load OpenSim documentation/knowledge documents.

    The knowledge file may contain either:

        {"documents": [...]}

    or:

        [...]

    or a dictionary containing named documents.
    """

    path = find_opensim_knowledge_file()

    if path is None:
        return []

    raw = load_json(path)

    documents: List[Dict[str, Any]] = []

    if isinstance(raw, list):
        candidates = raw

    elif isinstance(raw, dict):
        if isinstance(
            raw.get("documents"),
            list,
        ):
            candidates = raw["documents"]

        elif isinstance(
            raw.get("knowledge"),
            list,
        ):
            candidates = raw["knowledge"]

        elif isinstance(
            raw.get("workflows"),
            list,
        ):
            candidates = raw["workflows"]

        else:
            # Support dictionaries keyed by document ID.
            candidates = []

            for key, value in raw.items():
                if isinstance(value, dict):
                    item = dict(value)

                    item.setdefault(
                        "id",
                        str(key),
                    )

                    candidates.append(item)

    else:
        candidates = []

    for document in candidates:

        if not isinstance(document, dict):
            continue

        item = dict(document)

        item.setdefault(
            "source",
            "opensim_documentation",
        )

        item.setdefault(
            "generalizable",
            True,
        )

        item.setdefault(
            "source_file",
            str(path),
        )

        documents.append(item)

    return documents


def load_expert_documents() -> List[Dict[str, Any]]:
    """
    Load expert-engineer knowledge.

    Expert knowledge is stored separately from OpenSim documentation because
    it represents engineering judgment, conventions, and decisions that may
    not be explicitly documented by OpenSim.
    """

    if not EXPERT_KNOWLEDGE.exists():
        return []

    raw = load_json(
        EXPERT_KNOWLEDGE
    )

    if isinstance(raw, list):
        candidates = raw

    elif isinstance(raw, dict):

        if isinstance(
            raw.get("documents"),
            list,
        ):
            candidates = raw["documents"]

        elif isinstance(
            raw.get("knowledge"),
            list,
        ):
            candidates = raw["knowledge"]

        else:
            candidates = []

            for key, value in raw.items():

                if isinstance(value, dict):

                    item = dict(value)

                    item.setdefault(
                        "id",
                        str(key),
                    )

                    candidates.append(item)

    else:
        candidates = []

    documents = []

    for document in candidates:

        if not isinstance(document, dict):
            continue

        item = dict(document)

        item.setdefault(
            "source",
            "expert_engineer",
        )

        item.setdefault(
            "generalizable",
            True,
        )

        item.setdefault(
            "source_file",
            str(EXPERT_KNOWLEDGE),
        )

        documents.append(item)

    return documents


# ---------------------------------------------------------------------------
# DOCUMENT SEARCH
# ---------------------------------------------------------------------------

def document_text(
    document: Dict[str, Any],
) -> str:
    """
    Convert a knowledge document into searchable text.

    Important fields are explicitly included first so that a concise
    engineering document is not diluted by metadata.
    """

    important_fields = [
        "title",
        "concept",
        "question",
        "purpose",
        "description",
        "answer",
        "principles",
        "requirements",
        "inputs",
        "outputs",
        "implementation_notes",
        "common_errors",
        "workflow",
        "tags",
    ]

    parts: List[str] = []

    for field in important_fields:

        value = document.get(field)

        if value is None:
            continue

        if isinstance(value, list):

            for item in value:
                parts.append(
                    str(item)
                )

        elif isinstance(value, dict):

            parts.append(
                json.dumps(
                    value,
                    ensure_ascii=False,
                )
            )

        else:

            parts.append(
                str(value)
            )

    return " ".join(parts)


def search_documents(
    query: str,
    documents: Iterable[Dict[str, Any]],
    limit: int = 10,
    generalizable_only: bool = False,
) -> List[Dict[str, Any]]:
    """
    Search knowledge documents.

    Scoring is intentionally transparent:

        65% lexical overlap
        25% phrase overlap
        10% source/generalizability bonus
    """

    results = []

    for document in documents:

        if (
            generalizable_only
            and not document.get(
                "generalizable",
                False,
            )
        ):
            continue

        text = document_text(
            document
        )

        lexical = lexical_score(
            query,
            text,
        )

        phrase = phrase_score(
            query,
            text,
        )

        if lexical == 0 and phrase == 0:
            continue

        source = str(
            document.get(
                "source",
                "",
            )
        ).lower()

        source_bonus = 0.0

        if source == "opensim_documentation":
            source_bonus = 0.10

        elif (
            source == "expert_engineer"
            and document.get(
                "generalizable",
                False,
            )
        ):
            source_bonus = 0.08

        elif source == "expert_engineer":
            source_bonus = 0.03

        score = (
            0.65 * lexical
            + 0.25 * phrase
            + source_bonus
        )

        results.append(
            {
                "score": round(
                    min(score, 1.0),
                    4,
                ),
                "lexical_score": round(
                    lexical,
                    4,
                ),
                "phrase_score": round(
                    phrase,
                    4,
                ),
                "source": document.get(
                    "source"
                ),
                "generalizable": document.get(
                    "generalizable",
                    False,
                ),
                "document": document,
            }
        )

    results.sort(
        key=lambda item: (
            item["score"],
            item["lexical_score"],
            item["phrase_score"],
        ),
        reverse=True,
    )

    return results[:limit]


# ---------------------------------------------------------------------------
# QUESTION CLASSIFICATION
# ---------------------------------------------------------------------------

def detect_topics(
    question: str,
) -> List[str]:
    """
    Identify broad engineering topics.

    This is deliberately conservative. It is used primarily to identify
    missing implementation knowledge and to choose expert questions.
    """

    q = normalize_text(question)

    topics = []

    topic_terms = {
        "external_loads": [
            "external load",
            "external loads",
            "ground reaction",
            "grf",
            "force plate",
            "forceplate",
            "center of pressure",
            "cop",
            "free moment",
        ],
        "scaling": [
            "scale",
            "scaling",
            "anthropometry",
            "marker scaling",
        ],
        "inverse_kinematics": [
            "inverse kinematics",
            "ik",
            "marker tracking",
        ],
        "inverse_dynamics": [
            "inverse dynamics",
            "id",
            "joint moment",
            "net moment",
        ],
        "static_optimization": [
            "static optimization",
            "so",
            "muscle force",
            "reserve",
        ],
        "muscle_driven": [
            "muscle driven",
            "muscle-driven",
            "computed muscle control",
            "cmc",
        ],
        "emg": [
            "emg",
            "electromyography",
            "activation",
        ],
        "opensim_models": [
            "model",
            "osim",
            "musculoskeletal model",
        ],
        "matlab": [
            "matlab",
            ".m",
            "script",
            "function",
        ],
        "statistics": [
            "statistics",
            "statistical",
            "anova",
            "ttest",
            "t test",
            "mixed model",
            "regression",
            "p value",
            "p-value",
        ],
        "postprocessing": [
            "post process",
            "postprocess",
            "analysis script",
            "graph",
            "plot",
            "figure",
            "subject data",
        ],
    }

    for topic, terms in topic_terms.items():

        if any(
            term in q
            for term in terms
        ):
            topics.append(topic)

    return topics


# ---------------------------------------------------------------------------
# EXPERT QUESTION GENERATION
# ---------------------------------------------------------------------------

def build_expert_questions(
    question: str,
    topics: List[str],
) -> List[str]:
    """
    Generate high-value questions for the expert engineer.

    These questions are deliberately about concrete engineering decisions,
    not abstract preferences.
    """

    questions: List[str] = []

    if "external_loads" in topics:

        questions.extend(
            [
                (
                    "Which force-plate signals should be used: "
                    "force only, or force plus center of pressure "
                    "and free moment?"
                ),
                (
                    "How should force-plate contacts be assigned "
                    "to the left and right feet?"
                ),
                (
                    "What coordinate-system convention should "
                    "the new project use?"
                ),
                (
                    "How should ambiguous or overlapping "
                    "force-plate contacts be handled?"
                ),
            ]
        )

    if "scaling" in topics:

        questions.extend(
            [
                (
                    "Which markers and measurements should drive "
                    "subject-specific model scaling?"
                ),
                (
                    "How should scaling failures or poor marker "
                    "agreement be handled?"
                ),
            ]
        )

    if "inverse_kinematics" in topics:

        questions.extend(
            [
                (
                    "Which markers should be tracked during IK, "
                    "and which should be excluded?"
                ),
                (
                    "How should IK marker weights and coordinate "
                    "weights be selected?"
                ),
                (
                    "What residual error is considered acceptable "
                    "for IK in this workflow?"
                ),
            ]
        )

    if "inverse_dynamics" in topics:

        questions.extend(
            [
                (
                    "Which external loads should be supplied "
                    "to inverse dynamics?"
                ),
                (
                    "How should the inverse-dynamics analysis "
                    "time window be selected?"
                ),
            ]
        )

    if "static_optimization" in topics:

        questions.extend(
            [
                (
                    "Which muscles and reserve actuators should "
                    "be included in static optimization?"
                ),
                (
                    "How should reserve actuators be constrained "
                    "or modified?"
                ),
            ]
        )

    if "emg" in topics:

        questions.extend(
            [
                (
                    "How should EMG signals be filtered, normalized, "
                    "and time-aligned with OpenSim analyses?"
                ),
                (
                    "Which EMG processing decisions are considered "
                    "standard for new projects?"
                ),
            ]
        )

    if "statistics" in topics:

        questions.extend(
            [
                (
                    "What statistical model should be used for "
                    "the planned subject-level analysis?"
                ),
                (
                    "Which variables and time-normalization method "
                    "should be used for statistical analysis?"
                ),
            ]
        )

    if "postprocessing" in topics:

        questions.extend(
            [
                (
                    "How should subject-level OpenSim outputs be "
                    "organized before group-level analysis?"
                ),
                (
                    "Which summary measures and plots should "
                    "the analysis script generate?"
                ),
            ]
        )

    if not questions:

        questions.extend(
            [
                (
                    "What engineering convention should the new "
                    "project follow for this operation?"
                ),
                (
                    "What implementation detail is important that "
                    "OpenSim documentation does not specify?"
                ),
            ]
        )

    # Remove duplicates while preserving order.
    unique = []

    for item in questions:

        if item not in unique:
            unique.append(item)

    return unique[:8]


# ---------------------------------------------------------------------------
# CONFIDENCE
# ---------------------------------------------------------------------------

def assess_confidence(
    results: List[Dict[str, Any]],
) -> float:
    """
    Convert search results into a conservative confidence estimate.

    The agent should not claim strong implementation knowledge simply because
    several weak documents matched the same keywords.
    """

    if not results:
        return 0.0

    top = results[0]["score"]

    second = (
        results[1]["score"]
        if len(results) > 1
        else 0.0
    )

    strong_results = sum(
        1
        for item in results[:5]
        if item["score"] >= 0.45
    )

    confidence = top

    if strong_results >= 2:
        confidence += 0.10

    if second >= 0.45:
        confidence += 0.05

    # Keep confidence bounded.
    return round(
        min(confidence, 1.0),
        3,
    )


# ---------------------------------------------------------------------------
# ANSWER BUILDING
# ---------------------------------------------------------------------------

def compact_document(
    document: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Return the useful engineering portions of a knowledge document.
    """

    fields = [
        "id",
        "title",
        "concept",
        "purpose",
        "description",
        "question",
        "answer",
        "workflow",
        "principles",
        "requirements",
        "inputs",
        "outputs",
        "implementation_notes",
        "common_errors",
        "tags",
        "generalizable",
        "source",
        "source_file",
    ]

    result = {}

    for field in fields:

        if field in document:
            result[field] = document[field]

    return result


def build_answer(
    question: str,
    results: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Build a structured answer payload.

    The knowledge agent intentionally returns evidence rather than generating
    unsupported engineering prose. A downstream LLM can use this structured
    evidence to formulate a natural-language response.
    """

    if not results:

        return {
            "status": "knowledge_gap",
            "confidence": 0.0,
            "message": (
                "The current general OpenSim knowledge base "
                "does not contain enough information to answer "
                "this reliably."
            ),
        }

    confidence = assess_confidence(
        results
    )

    if confidence < 0.40:

        return {
            "status": "knowledge_gap",
            "confidence": confidence,
            "message": (
                "The current general OpenSim knowledge base "
                "contains related information, but not enough "
                "implementation-specific guidance to answer "
                "reliably."
            ),
        }

    return {
        "status": "knowledge_available",
        "confidence": confidence,
        "message": (
            "Relevant general OpenSim engineering knowledge "
            "is available."
        ),
        "evidence": [
            {
                "score": item["score"],
                "lexical_score": item[
                    "lexical_score"
                ],
                "phrase_score": item[
                    "phrase_score"
                ],
                "source": item["source"],
                "generalizable": item[
                    "generalizable"
                ],
                "document": compact_document(
                    item["document"]
                ),
            }
            for item in results
        ],
    }


# ---------------------------------------------------------------------------
# MAIN KNOWLEDGE QUERY
# ---------------------------------------------------------------------------

def ask(
    question: str,
    include_project_specific: bool = False,
) -> Dict[str, Any]:
    """
    Main knowledge-agent operation.

    Default behavior:

        OpenSim documentation
        +
        generalizable expert knowledge

    Project-specific expert knowledge is excluded by default.
    """

    question = question.strip()

    if not question:

        return {
            "status": "clarification",
            "confidence": 0.0,
            "message": (
                "Please provide an OpenSim engineering question."
            ),
        }

    opensim_documents = (
        load_opensim_documents()
    )

    expert_documents = (
        load_expert_documents()
    )

    generalizable_expert = [
        document
        for document in expert_documents
        if document.get(
            "generalizable",
            False,
        )
    ]

    if include_project_specific:

        searchable_expert = expert_documents

    else:

        searchable_expert = generalizable_expert

    all_documents = (
        opensim_documents
        + searchable_expert
    )

    results = search_documents(
        question,
        all_documents,
        limit=10,
        generalizable_only=False,
    )

    response = build_answer(
        question,
        results,
    )

    # If evidence is weak, explicitly identify the knowledge gap.
    if response["status"] == "knowledge_gap":

        topics = detect_topics(
            question
        )

        response[
            "knowledge_gaps"
        ] = [
            (
                "The knowledge base does not contain "
                "sufficient implementation-specific guidance."
            ),
        ]

        if "external_loads" in topics:

            response[
                "knowledge_gaps"
            ].append(
                (
                    "Force-plate data conventions, application "
                    "points, coordinate systems, and file-generation "
                    "details may require expert clarification."
                )
            )

        response[
            "expert_questions"
        ] = build_expert_questions(
            question,
            topics,
        )

        # Do not expose weak evidence as if it answered the question.
        response.pop(
            "evidence",
            None,
        )

    return response


# ---------------------------------------------------------------------------
# SUMMARY
# ---------------------------------------------------------------------------

def summary() -> Dict[str, Any]:
    """Return knowledge-base statistics."""

    opensim_documents = (
        load_opensim_documents()
    )

    expert_documents = (
        load_expert_documents()
    )

    generalizable = [
        document
        for document in expert_documents
        if document.get(
            "generalizable",
            False,
        )
    ]

    project_specific = [
        document
        for document in expert_documents
        if not document.get(
            "generalizable",
            False,
        )
    ]

    return {
        "opensim_documents": len(
            opensim_documents
        ),
        "expert_documents": len(
            expert_documents
        ),
        "generalizable_expert_documents": len(
            generalizable
        ),
        "project_specific_expert_documents": len(
            project_specific
        ),
        "expert_search_available": bool(
            expert_documents
        ),
        "opensim_knowledge_file": (
            str(find_opensim_knowledge_file())
            if find_opensim_knowledge_file()
            else None
        ),
        "expert_knowledge_file": (
            str(EXPERT_KNOWLEDGE)
            if EXPERT_KNOWLEDGE.exists()
            else None
        ),
    }


# ---------------------------------------------------------------------------
# EXPERT SEARCH
# ---------------------------------------------------------------------------

def expert_search(
    query: str,
    generalizable_only: bool = False,
    limit: int = 10,
) -> Dict[str, Any]:
    """Search the expert-engineer knowledge base directly."""

    documents = load_expert_documents()

    results = search_documents(
        query,
        documents,
        limit=limit,
        generalizable_only=generalizable_only,
    )

    return {
        "status": "search_complete",
        "query": query,
        "results": results,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    """
    Build CLI parser.

    Both of these are intentionally supported:

        python -m agent.knowledge_agent "question"

    and:

        python -m agent.knowledge_agent ask "question"
    """

    parser = argparse.ArgumentParser(
        description=(
            "General OpenSim engineering knowledge agent"
        )
    )

    subparsers = parser.add_subparsers(
        dest="command"
    )

    # ------------------------------------------------------------------
    # ASK
    # ------------------------------------------------------------------

    ask_parser = subparsers.add_parser(
        "ask",
        help="Ask an OpenSim engineering question",
    )

    ask_parser.add_argument(
        "question",
        nargs="+",
        help="Engineering question",
    )

    ask_parser.add_argument(
        "--include-project-specific",
        action="store_true",
        help=(
            "Include project-specific expert knowledge. "
            "Normally project-specific knowledge is excluded."
        ),
    )

    # ------------------------------------------------------------------
    # SUMMARY
    # ------------------------------------------------------------------

    subparsers.add_parser(
        "summary",
        help="Show knowledge-base statistics",
    )

    # ------------------------------------------------------------------
    # EXPERT SEARCH
    # ------------------------------------------------------------------

    expert_parser = subparsers.add_parser(
        "expert-search",
        help="Search expert-engineer knowledge",
    )

    expert_parser.add_argument(
        "query",
        nargs="+",
        help="Search query",
    )

    expert_parser.add_argument(
        "--generalizable-only",
        action="store_true",
        help=(
            "Return only generalizable expert knowledge"
        ),
    )

    expert_parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Maximum number of results",
    )

    return parser


def run_cli(
    argv: Optional[List[str]] = None,
) -> int:
    """
    Execute the command-line interface.

    The direct-question compatibility behavior is implemented before normal
    argparse subcommand parsing.
    """

    if argv is None:
        argv = sys.argv[1:]

    # --------------------------------------------------------------
    # Backwards-compatible direct-question interface
    #
    # This allows:
    #
    # python -m agent.knowledge_agent "How does IK work?"
    #
    # without requiring "ask".
    # --------------------------------------------------------------

    if argv:

        first = argv[0]

        known_commands = {
            "ask",
            "summary",
            "expert-search",
            "-h",
            "--help",
        }

        if (
            first not in known_commands
            and not first.startswith("-")
        ):

            question = " ".join(argv)

            result = ask(
                question
            )

            print(
                json.dumps(
                    result,
                    indent=2,
                    ensure_ascii=False,
                )
            )

            return 0

    parser = build_parser()

    args = parser.parse_args(
        argv
    )

    if args.command == "ask":

        question = " ".join(
            args.question
        )

        result = ask(
            question,
            include_project_specific=(
                args.include_project_specific
            ),
        )

        print(
            json.dumps(
                result,
                indent=2,
                ensure_ascii=False,
            )
        )

        return 0

    if args.command == "summary":

        result = summary()

        print(
            json.dumps(
                result,
                indent=2,
                ensure_ascii=False,
            )
        )

        return 0

    if args.command == "expert-search":

        query = " ".join(
            args.query
        )

        result = expert_search(
            query,
            generalizable_only=(
                args.generalizable_only
            ),
            limit=args.limit,
        )

        print(
            json.dumps(
                result,
                indent=2,
                ensure_ascii=False,
            )
        )

        return 0

    parser.print_help()

    return 0


# ---------------------------------------------------------------------------
# MODULE ENTRY POINT
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    raise SystemExit(
        run_cli()
    )

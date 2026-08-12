from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


BASE = Path(__file__).resolve().parent.parent
EXPERT_DIR = BASE / "knowledge" / "expert"

DECISIONS_FILE = EXPERT_DIR / "decisions.json"
QUESTIONS_FILE = EXPERT_DIR / "unanswered_questions.json"


def _load(path: Path) -> List[Dict[str, Any]]:

    if not path.exists():
        return []

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        return data

    return data.get("items", [])


def _save(
    path: Path,
    items: List[Dict[str, Any]],
) -> None:

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(path, "w", encoding="utf-8") as f:

        json.dump(
            items,
            f,
            indent=2,
        )


def record_question(
    question: str,
    context: str = "",
) -> Dict[str, Any]:

    questions = _load(
        QUESTIONS_FILE
    )

    item = {
        "question": question,
        "context": context,
        "created":
            datetime.now().isoformat(),
        "status": "unanswered",
    }

    questions.append(item)

    _save(
        QUESTIONS_FILE,
        questions,
    )

    return item


def record_decision(
    question: str,
    answer: str,
    domain: str,
    notes: str = "",
) -> Dict[str, Any]:

    decisions = _load(
        DECISIONS_FILE
    )

    item = {
        "question": question,
        "answer": answer,
        "domain": domain,
        "notes": notes,
        "source": "expert",
        "confidence": "expert",
        "created":
            datetime.now().isoformat(),
        "generalizable": True,
    }

    decisions.append(item)

    _save(
        DECISIONS_FILE,
        decisions,
    )

    return item


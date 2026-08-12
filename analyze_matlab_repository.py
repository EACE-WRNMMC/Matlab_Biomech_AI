from pathlib import Path
import re
import json


# --------------------------------------------------
# Configuration
# --------------------------------------------------

REPO = Path(
    "/home/sparky/MatlabRepo"
)

OUTPUT = Path(
    "matlab_repository_map.json"
)


# --------------------------------------------------
# MATLAB filtering
# --------------------------------------------------

IGNORE_CALLS = {
    # MATLAB syntax
    "if",
    "for",
    "while",
    "switch",
    "case",
    "otherwise",
    "function",
    "classdef",

    # common built-ins
    "abs",
    "cell",
    "clear",
    "disp",
    "double",
    "exist",
    "figure",
    "genpath",
    "isempty",
    "length",
    "load",
    "max",
    "min",
    "num2str",
    "ones",
    "plot",
    "save",
    "size",
    "sprintf",
    "strcat",
    "string",
    "struct",
    "sum",
    "table",
    "zeros",

    # common false positives
    "error",
    "warning",
    "name",
    "reference",
    "necessary",
    "containing",
    "ignore",
    "icon",
}


CALL_PATTERN = re.compile(
    r"\b([A-Za-z]\w*)\s*\("
)


FUNCTION_PATTERN = re.compile(
    r"^\s*function\b",
    re.MULTILINE
)


CLASS_PATTERN = re.compile(
    r"^\s*classdef\b",
    re.MULTILINE
)


# --------------------------------------------------
# Helpers
# --------------------------------------------------

def remove_comments(text):

    lines = []

    for line in text.splitlines():

        if "%" in line:

            line = line.split(
                "%"
            )[0]

        lines.append(line)


    return "\n".join(lines)



def classify_file(text):

    if CLASS_PATTERN.search(text):
        return "class"

    if FUNCTION_PATTERN.search(text):
        return "function"

    return "script"



def identify_project(relative):

    parts = relative.parts

    if "Raw" in parts:

        idx = parts.index(
            "Raw"
        )

        if len(parts) > idx + 1:
            return parts[idx + 1]


    return "Unknown"



def extract_calls(text):

    text = remove_comments(
        text
    )


    calls = set()


    for match in CALL_PATTERN.finditer(
        text
    ):

        name = match.group(1)


        if name not in IGNORE_CALLS:
            calls.add(name)


    return sorted(
        calls
    )



# --------------------------------------------------
# Analyze repository
# --------------------------------------------------

print(
    f"Scanning {REPO}"
)


records = []


for file in REPO.rglob("*.m"):

    try:

        text = file.read_text(
            encoding="utf-8",
            errors="ignore"
        )

    except Exception:

        continue


    relative = file.relative_to(
        REPO
    )


    records.append(
        {
            "file":
                str(relative),

            "absolute_path":
                str(file),

            "type":
                classify_file(text),

            "project":
                identify_project(
                    relative
                ),

            "calls":
                extract_calls(text),

            "lines":
                len(
                    text.splitlines()
                )
        }
    )



with OUTPUT.open(
    "w"
) as f:

    json.dump(
        records,
        f,
        indent=2
    )


print()
print(
    f"Analyzed {len(records)} MATLAB files"
)

print(
    f"Saved {OUTPUT}"
)


print()
print(
    "Project summary:"
)


summary = {}


for r in records:

    key = (
        r["project"],
        r["type"]
    )

    summary[key] = (
        summary.get(key, 0)
        + 1
    )


for key, value in sorted(
    summary.items()
):

    print(
        f"{key}: {value}"
    )

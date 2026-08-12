#!/usr/bin/env python3

import os
import re
import json
from pathlib import Path


ROOT = Path("/home/sparky/MatlabRepo/Raw")
OUTPUT = Path("matlab_knowledge")

OUTPUT.mkdir(exist_ok=True)


COMPONENT_TYPES = {
    "MoCapTools": "external_library",
    "MatlabStaticOptimization": "external_library",
    "SlackMatlab": "external_library",
    "OI": "research_project",
    "SFxO": "research_project",
    "SpineHealth": "research_project",
    "OpenSim": "installation",
}


IGNORE_DIRS = {
    ".git",
    ".venv",
    "__pycache__",
}


def find_components():

    components = []

    for name, ctype in COMPONENT_TYPES.items():

        path = ROOT / name

        if path.exists():

            components.append(
                {
                    "name": name,
                    "type": ctype,
                    "path": str(path)
                }
            )

    return components



def extract_functions(filepath):

    functions = []

    try:
        text = filepath.read_text(
            errors="ignore"
        )

    except:
        return functions


    matches = re.findall(
        r"^\s*function\s+(?:\[[^\]]*\]\s*=\s*)?(\w+)",
        text,
        re.MULTILINE
    )


    for m in matches:
        functions.append(m)


    return functions



def extract_calls(filepath):

    calls = []

    try:
        text = filepath.read_text(
            errors="ignore"
        )

    except:
        return calls


    # crude MATLAB function call detection
    candidates = re.findall(
        r"\b([A-Za-z]\w*)\s*\(",
        text
    )


    matlab_keywords = {
        "if",
        "for",
        "while",
        "switch",
        "case",
        "function",
        "end",
        "plot",
        "figure"
    }


    for c in candidates:

        if c not in matlab_keywords:
            calls.append(c)


    return sorted(set(calls))



def scan_matlab_files():

    functions = []
    dependencies = []


    for root, dirs, files in os.walk(ROOT):

        dirs[:] = [
            d for d in dirs
            if d not in IGNORE_DIRS
        ]


        for file in files:

            if not file.endswith(".m"):
                continue


            path = Path(root) / file


            funcs = extract_functions(path)

            owner = path.parts[0]


            for f in funcs:

                functions.append(
                    {
                        "function": f,
                        "file": str(path),
                        "component": owner
                    }
                )


            calls = extract_calls(path)


            dependencies.append(
                {
                    "file": str(path),
                    "component": owner,
                    "calls": calls
                }
            )


    return functions, dependencies



def build_project_summary(
    components,
    functions
):

    summary = []


    for c in components:

        funcs = [
            f["function"]
            for f in functions
            if f["component"] == c["name"]
        ]


        summary.append(
            {
                "name": c["name"],
                "type": c["type"],
                "path": c["path"],
                "function_count": len(funcs)
            }
        )


    return summary



def main():

    print("Scanning MATLAB repository...")


    components = find_components()

    functions, dependencies = scan_matlab_files()


    projects = [
        c for c in components
        if c["type"] == "research_project"
    ]


    summary = build_project_summary(
        components,
        functions
    )


    with open(
        OUTPUT / "libraries.json",
        "w"
    ) as f:

        json.dump(
            [
                c for c in components
                if c["type"] == "external_library"
            ],
            f,
            indent=2
        )


    with open(
        OUTPUT / "projects.json",
        "w"
    ) as f:

        json.dump(
            projects,
            f,
            indent=2
        )


    with open(
        OUTPUT / "functions.json",
        "w"
    ) as f:

        json.dump(
            functions,
            f,
            indent=2
        )


    with open(
        OUTPUT / "dependencies.json",
        "w"
    ) as f:

        json.dump(
            dependencies,
            f,
            indent=2
        )


    with open(
        OUTPUT / "summary.json",
        "w"
    ) as f:

        json.dump(
            summary,
            f,
            indent=2
        )


    print()
    print("Knowledge built")
    print("----------------")
    print(f"Components: {len(components)}")
    print(f"Functions: {len(functions)}")
    print(f"Files scanned: {len(dependencies)}")
    print()
    print(f"Output: {OUTPUT}")



if __name__ == "__main__":
    main()

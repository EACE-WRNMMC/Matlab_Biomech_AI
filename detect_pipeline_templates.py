import json
from pathlib import Path
from collections import defaultdict
import re


data = json.loads(
    Path("matlab_repository_map.json").read_text()
)


scripts = [
    x for x in data
    if x["type"] == "script"
]


def normalize_filename(path):

    name = Path(path).stem

    # remove subject identifiers

    replacements = [
        r"WR\d+",
        r"B\d+",
        r"SF\d+",
        r"SH_[A-Z]+\d+",
        r"\d+"
    ]

    for r in replacements:
        name = re.sub(r, "", name)

    return name


def workflow_signature(script):

    calls = set(script["calls"])

    # Remove generic MATLAB functions

    ignore = {
        "load",
        "save",
        "plot",
        "figure",
        "disp",
        "fprintf",
        "dir",
        "files",
        "length",
        "size",
        "mean",
        "max",
        "min",
        "cellfun",
        "char",
        "string"
    }

    calls -= ignore


    return {
        "name": normalize_filename(
            script["file"]
        ),

        "calls": calls,

        "project": script["project"]
    }



patterns = defaultdict(list)


for script in scripts:

    sig = workflow_signature(script)

    patterns[
        sig["name"]
    ].append(sig)



print(
    "\nPossible template families\n"
)


for name, items in sorted(
    patterns.items(),
    key=lambda x: len(x[1]),
    reverse=True
):

    if len(items) < 3:
        continue


    projects = set(
        x["project"]
        for x in items
    )


    print("="*70)

    print(
        "Template:",
        name
    )

    print(
        "Instances:",
        len(items)
    )

    print(
        "Projects:",
        projects
    )


    for x in items[:10]:

        print(
            " ",
            x["project"],
            x["calls"]
        )

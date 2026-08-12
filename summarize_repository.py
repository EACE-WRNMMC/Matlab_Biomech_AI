import json
from collections import Counter, defaultdict


INPUT = "matlab_repository_map.json"


with open(INPUT, "r") as f:
    records = json.load(f)


print(
    f"Total MATLAB files: {len(records)}"
)


print("\nProjects:")
projects = Counter(
    r["project"]
    for r in records
)

for name, count in projects.most_common():
    print(
        f"{name:30s} {count}"
    )


print("\nFile types:")

types = Counter(
    r["type"]
    for r in records
)

for name, count in types.items():
    print(
        f"{name:30s} {count}"
    )


print("\nScripts by project:")

scripts = defaultdict(list)

for r in records:

    if r["type"] == "script":
        scripts[r["project"]].append(r)


for project, items in sorted(
    scripts.items()
):

    print(
        f"\n{project}: {len(items)} scripts"
    )

    for item in items[:10]:

        print(
            "  ",
            item["file"]
        )

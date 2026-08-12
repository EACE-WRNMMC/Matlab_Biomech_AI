import json
from collections import defaultdict
from pathlib import Path


INPUT = "matlab_repository_map.json"


records = json.loads(
    Path(INPUT).read_text()
)


# Only analyze scripts
scripts = [
    r for r in records
    if r["type"] == "script"
]


def signature(script):

    calls = script["calls"]

    # Ignore tiny scripts
    if len(calls) < 3:
        return None

    return frozenset(calls)



clusters = defaultdict(list)


for script in scripts:

    sig = signature(script)

    if sig:

        clusters[sig].append(script)



# Keep only repeated patterns

interesting = [
    items
    for items in clusters.values()
    if len(items) > 1
]


interesting.sort(
    key=len,
    reverse=True
)


print(
    f"Found {len(interesting)} workflow patterns"
)


for i, cluster in enumerate(
    interesting[:20],
    start=1
):

    print()
    print("="*80)

    print(
        f"WORKFLOW CLUSTER {i}"
    )

    print(
        f"Members: {len(cluster)}"
    )

    common = set(
        cluster[0]["calls"]
    )

    for item in cluster[1:]:

        common &= set(
            item["calls"]
        )


    print()
    print(
        "Common functions:"
    )

    for c in sorted(common):
        print(
            " ",
            c
        )


    print()
    print(
        "Files:"
    )

    for item in cluster[:10]:

        print(
            " ",
            item["file"]
        )

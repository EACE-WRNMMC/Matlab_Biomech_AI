#!/usr/bin/env python3

import json


FILE="pipeline_knowledge_v2.json"


with open(FILE) as f:
    data=json.load(f)


for t in data:

    print("\n"+"="*70)

    print(
        t["template"]
    )

    print(
        "Confidence:",
        t["confidence"]
    )

    print(
        "Projects:",
        ", ".join(t["projects"])
    )

    print(
        "Stages:"
    )

    for s in t["workflow_stages"]:
        print(
            "  -",
            s
        )

    print(
        "Evidence:"
    )

    for k,v in t["stage_evidence"].items():

        print(
            " ",
            k,
            ":",
            ", ".join(v[:5])
        )

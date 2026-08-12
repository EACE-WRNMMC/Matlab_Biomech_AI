#!/usr/bin/env python3

import json


INPUT="pipeline_knowledge_v2.json"
OUTPUT="pipeline_documents.json"


with open(INPUT) as f:
    data=json.load(f)


documents=[]


for p in data:

    text=f"""
Pipeline:
{p['template']}

Description:
{p['description']}

Projects:
{', '.join(p['projects'])}

Workflow stages:
{', '.join(p['workflow_stages'])}

Important MATLAB functions:
{', '.join(p['key_functions'])}
"""


    documents.append({

        "id":p["template"],

        "text":text.strip(),

        "metadata":{
            "projects":p["projects"],
            "confidence":p["confidence"],
            "stages":p["workflow_stages"]
        }
    })


with open(OUTPUT,"w") as f:

    json.dump(
        documents,
        f,
        indent=2
    )


print(
    f"Created {OUTPUT}"
)

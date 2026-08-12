import json
import re
from collections import defaultdict


INPUT_FILE = "matlab_repository_map.json"
OUTPUT_FILE = "pipeline_knowledge.json"


# Functions that indicate workflow stages
STAGE_RULES = {
    "motion_capture_import": [
        "btkReadAcquisition",
        "C3D",
        "C3DtoTRC"
    ],

    "marker_processing": [
        "generateVirtualMarkers",
        "findGaitEvents",
        "findCleanFootstrikes"
    ],

    "open_sim_scaling": [
        "scale",
        "ScaleSet",
        "MasterScaleGenerator",
        "MarkerPlacer"
    ],

    "inverse_kinematics": [
        "IK",
        "InverseKinematics"
    ],

    "external_loads": [
        "ExtLoads",
        "vGRF",
        "ExternalLoads"
    ],

    "analysis": [
        "WBAM",
        "FootPower",
        "Power",
        "Analysis"
    ],

    "optimization": [
        "Optimization",
        "fminsearch",
        "Moco",
        "solve"
    ]
}


def detect_stages(functions):

    stages = []

    for stage, keywords in STAGE_RULES.items():

        for keyword in keywords:

            for func in functions:

                if keyword.lower() in func.lower():
                    stages.append(stage)
                    break

    return stages


def pipeline_name(stages):

    if "inverse_kinematics" in stages:
        if "motion_capture_import" in stages:
            return "Motion Capture Processing Pipeline"

    if "open_sim_scaling" in stages:
        return "OpenSim Scaling Workflow"

    if "optimization" in stages:
        return "Optimization Workflow"

    return "MATLAB Analysis Workflow"


def main():

    with open(INPUT_FILE) as f:
        repo = json.load(f)


    templates = defaultdict(list)


    # group by filename pattern
    for item in repo:

        filename = item["file"]

        name = filename.split("/")[-1]

        if "ProcessingScript" in name:
            templates["ProcessingScript"].append(item)

        elif "OIScaleFactorsFromDXA" in name:
            templates["DXA Scaling"].append(item)

        elif "StaticBodyweights" in name:
            templates["Static Bodyweight"].append(item)


    knowledge = []


    for template, files in templates.items():

        all_functions = set()

        projects = set()

        paths = []


        for f in files:

            all_functions.update(f["calls"])
            projects.add(f["project"])
            paths.append(f["file"])


        stages = detect_stages(all_functions)


        knowledge.append({

            "template": template,

            "pipeline_name":
                pipeline_name(stages),

            "instances":
                len(files),

            "projects":
                sorted(list(projects)),

            "workflow_stages":
                stages,

            "key_functions":
                sorted(list(all_functions)),

            "files":
                paths

        })


    with open(OUTPUT_FILE,"w") as f:

        json.dump(
            knowledge,
            f,
            indent=2
        )


    print()
    print("Created:", OUTPUT_FILE)

    for item in knowledge:
        print()
        print(item["pipeline_name"])
        print("Instances:", item["instances"])
        print("Stages:", item["workflow_stages"])



if __name__ == "__main__":
    main()

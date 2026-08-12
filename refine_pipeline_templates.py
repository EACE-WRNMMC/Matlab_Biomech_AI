#!/usr/bin/env python3

import json
from pathlib import Path


INPUT_FILE = "pipeline_knowledge.json"
OUTPUT_FILE = "pipeline_knowledge_v2.json"


TEMPLATE_RENAMES = {
    "_ProcessingScript": "SpineHealth_OpenSimPipeline",
    "ProcessingScript": "SpineHealth_OpenSimPipeline",
    "OIScaleFactorsFromDXA_R_WRNMMC": "OI_DXA_MarkerScaling",
    "StaticBodyweights": "Static Bodyweight",
    "ArmOptimization": "Arm Optimization",
}


STAGE_RULES = {
    "motion_capture_import": [
        "C3DtoTRC",
        "C3DtoMOT",
        "btkReadAcquisition",
        "readTRC",
        "readC3D",
    ],
    "marker_processing": [
        "MarkerPlacer",
        "generateVirtualMarkers",
        "DXAMarkerPlacer",
        "_Meas",
        "_Gen",
    ],
    "open_sim_scaling": [
        "Scale",
        "ScaleSet",
        "MasterScale",
        "AdjustVirtualMarkers",
        "Scaling",
    ],
    "inverse_kinematics": [
        "IK",
        "InverseKinematics",
        "getIKTask",
        "WobbleIK",
    ],
    "external_loads": [
        "ExtLoads",
        "GRF",
        "vGRF",
        "External",
    ],
    "analysis": [
        "FootPower",
        "Muscle",
        "Force",
        "Reserve",
        "WBAM",
    ],
}


def rename_template(name):
    return TEMPLATE_RENAMES.get(name, name)


def detect_stages(functions):
    stages = []
    evidence = {}

    for stage, keywords in STAGE_RULES.items():
        hits = []

        for fn in functions:
            for keyword in keywords:
                if keyword in fn:
                    hits.append(fn)
                    break

        if hits:
            stages.append(stage)
            evidence[stage] = sorted(set(hits[:10]))

    return stages, evidence


def estimate_confidence(template, stages, evidence, projects):
    score = 0.0

    if stages:
        score += min(len(stages) / 6, 1.0) * 0.5

    if len(evidence) >= 3:
        score += 0.25

    if len(projects) > 1:
        score += 0.15

    if template == "SpineHealth_OpenSimPipeline":
        score += 0.1

    return round(min(score, 0.99), 2)


def refine_template(template):
    name = rename_template(template.get("template", "Unknown"))

    functions = template.get("key_functions", [])
    projects = template.get("projects", [])

    stages, evidence = detect_stages(functions)

    confidence = estimate_confidence(
        name,
        stages,
        evidence,
        projects
    )

    return {
        "template": name,
        "pipeline_name": name,
        "confidence": confidence,
        "instances": template.get("instances", 0),
        "projects": projects,
        "workflow_stages": stages,
        "stage_evidence": evidence,
        "key_functions": functions[:100],
    }


def main():

    with open(INPUT_FILE, "r") as f:
        templates = json.load(f)

    refined = []

    for template in templates:
        refined.append(refine_template(template))

    with open(OUTPUT_FILE, "w") as f:
        json.dump(
            refined,
            f,
            indent=2
        )

    print(f"Wrote {OUTPUT_FILE}")
    print(f"Templates: {len(refined)}")


if __name__ == "__main__":
    main()

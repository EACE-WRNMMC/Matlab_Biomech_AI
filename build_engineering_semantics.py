from pathlib import Path
import json


KNOWLEDGE = Path("matlab_knowledge")


PIPELINE_TERMS = {

    "data_import": [
        "C3DtoTRC",
        "C3DtoMOT",
        "btkReadAcquisition",
        "load_data"
    ],

    "marker_processing": [
        "MarkerPlacer",
        "generateVirtualMarkers",
        "AdjustVirtualMarkers"
    ],

    "scaling": [
        "ScaleSet",
        "MasterScaleGenerator"
    ],

    "inverse_kinematics": [
        "IK"
    ],

    "external_loads": [
        "ExtLoads",
        "ExternalLoads",
        "GRFMot",
        "ForcePlate"
    ],

    "inverse_dynamics": [
        "_ID",
        "InverseDynamics"
    ],

    "static_optimization": [
        "CustomSO",
        "StaticOptimization",
        "SO_"
    ],

    "emg_processing": [
        "EMG",
        "Muscle"
    ],

    "analysis": [
        "Analysis",
        "Plot",
        "Summary"
    ]
}



def classify_function(name):

    stages=[]

    for stage,terms in PIPELINE_TERMS.items():

        for t in terms:

            if t.lower() in name.lower():

                stages.append(stage)
                break

    return stages



def process_project(project_file):

    with open(project_file) as f:
        project=json.load(f)


    result={

        "project":
            project["project"],

        "pipeline_type":
            "OpenSim biomechanics subject processing",

        "entry_scripts":[],

        "stages":{},

        "files":[]

    }


    for stage in PIPELINE_TERMS:
        result["stages"][stage]=[]



    for file in project["files"]:

        path=file["path"]

        calls=file.get(
            "calls",
            []
        )


        stages=set()


        for c in calls:
            stages.update(
                classify_function(c)
            )


        record={

            "file":path,

            "stages":
                list(stages),

            "functions":
                calls[:]

        }


        result["files"].append(record)


        for s in stages:

            result["stages"][s].append(
                path
            )


        if (
            "ProcessingScript" in path
            and "Scripts/" in path
        ):

            result["entry_scripts"].append(
                path
            )


    return result



def main():

    output={}


    for project in [
        "OI",
        "SFxO",
        "SpineHealth"
    ]:

        f=KNOWLEDGE / "projects" / (
            project+".json"
        )


        if f.exists():

            print(
                "Processing",
                project
            )

            output[project]=process_project(
                f
            )


    with open(
        KNOWLEDGE /
        "engineering_semantics.json",
        "w"
    ) as f:

        json.dump(
            output,
            f,
            indent=2
        )


    print(
        "Saved engineering_semantics.json"
    )



if __name__=="__main__":
    main()

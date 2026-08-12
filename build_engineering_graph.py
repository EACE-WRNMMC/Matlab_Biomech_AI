from pathlib import Path
import json


KNOWLEDGE = Path("matlab_knowledge")


def load(name):
    with open(KNOWLEDGE / name) as f:
        return json.load(f)


def save(name,data):
    with open(KNOWLEDGE / name,"w") as f:
        json.dump(
            data,
            f,
            indent=2
        )


def main():

    print("Building engineering graph...")


    files = load(
        "matlab_files.json"
    )

    projects = {}


    for f in files:

        project=f.get(
            "project"
        )

        if project not in [
            "OI",
            "SFxO",
            "SpineHealth"
        ]:
            continue


        if project not in projects:

            projects[project]={
                "project":project,
                "entry_scripts":[],
                "processing_scripts":[],
                "helpers":[],
                "functions":[],
                "stages":set()
            }


        entry=f["file"]


        if "ProcessingScript" in entry:

            projects[project][
                "processing_scripts"
            ].append(
                entry
            )


            if entry not in projects[project]["entry_scripts"]:

                projects[project]["entry_scripts"].append(
                    entry
                )


        if "HelperScripts" in entry:

            projects[project][
                "helpers"
            ].append(
                entry
            )


        projects[project][
            "functions"
        ].extend(
            f.get(
                "functions",
                []
            )
        )


        stage=f.get(
            "stage"
        )

        if stage:

            projects[project][
                "stages"
            ].add(stage)


    for p in projects:

        projects[p]["stages"]=list(
            projects[p]["stages"]
        )


    graph={

        "description":
        """
Engineering knowledge graph for MATLAB/OpenSim biomechanics workflows.
Projects contain subject processing pipelines,
helper scripts, toolbox dependencies,
and analysis stages.
""",

        "projects":
        projects,


        "concepts":{

            "new_subject":
            {
                "description":
                """
Creating a new subject requires adapting an existing
subject processing script rather than starting from scratch.
""",

                "workflow":
                [
                    "copy existing ProcessingScript",
                    "modify subject identifiers",
                    "update data paths",
                    "verify marker placer",
                    "verify scaling model",
                    "run IK",
                    "generate external loads",
                    "run inverse dynamics",
                    "run static optimization"
                ]
            },


            "ground_reaction_force":
            {
                "related_projects":
                [
                    "OI",
                    "SFxO",
                    "SpineHealth"
                ],

                "workflow_stage":
                "external_loads",

                "tools":
                [
                    "BTK",
                    "MoCapTools",
                    "createExternalLoads"
                ]
            },


            "static_optimization":
            {
                "primary_library":
                "MatlabStaticOptimization",

                "called_by":
                [
                    "SFxO",
                    "OI",
                    "SpineHealth"
                ]
            }

        }

    }


    save(
        "engineering_graph.json",
        graph
    )


    print(
        "Saved engineering_graph.json"
    )


if __name__=="__main__":
    main()

import json
from pathlib import Path


KNOWLEDGE = Path("matlab_knowledge")


PROJECT_SEMANTICS = {

    "OI": {
        "description":
            "Osteogenesis Imperfecta biomechanics project. "
            "Contains subject-specific motion capture processing scripts, "
            "DXA marker scaling workflows, OpenSim scaling, inverse kinematics, "
            "external loads, and analysis pipelines.",

        "folders": {
            "Scripts":
                "Subject-specific processing pipelines and marker placement scripts.",
            "Analysis":
                "Second-level analysis scripts operating on processed OpenSim outputs."
        },

        "typical_pipeline": [
            "C3DtoTRC",
            "marker placement",
            "virtual marker generation",
            "OpenSim scaling",
            "inverse kinematics",
            "external loads",
            "kinetic analysis"
        ]
    },


    "SFxO": {
        "description":
            "SFxO biomechanics project. Contains subject processing workflows "
            "and static optimization analysis.",

        "folders": {
            "Scripts":
                "Subject processing and OpenSim workflows.",
            "Analysis":
                "Static optimization and downstream analyses."
        },

        "typical_pipeline": [
            "motion capture import",
            "marker processing",
            "OpenSim scaling",
            "inverse kinematics",
            "static optimization",
            "muscle force analysis"
        ]
    },


    "SpineHealth": {
        "description":
            "SpineHealth biomechanics project. Contains multiple OpenSim "
            "processing pipelines including CTRL, TTA, and other subject groups.",

        "folders": {
            "Scripts":
                "Subject processing scripts.",
            "Analysis":
                "Higher-level biomechanical analysis."
        },

        "typical_pipeline": [
            "motion capture import",
            "marker processing",
            "OpenSim scaling",
            "inverse kinematics",
            "external loads",
            "musculoskeletal analysis"
        ]
    }
}


LIBRARY_SEMANTICS = {

    "MoCapTools": {
        "description":
            "MATLAB wrapper library for motion capture processing. "
            "Provides C3D/TRC/MOT conversion, OpenSim utilities, "
            "and biomechanics helper functions.",

        "important_functions": [
            "C3DtoTRC",
            "C3DtoMOT",
            "readTRC",
            "writeTRC"
        ]
    },


    "MatlabStaticOptimization": {
        "description":
            "Custom MATLAB static optimization functions used by SFxO "
            "for muscle force estimation.",

        "important_functions": [
            "static optimization",
            "muscle force"
        ]
    },


    "SlackMatlab": {
        "description":
            "MATLAB interface for sending messages to Slack from scripts."
    }
}



def main():

    with open(KNOWLEDGE/"projects.json") as f:
        projects=json.load(f)


    output={
        "projects": PROJECT_SEMANTICS,
        "libraries": LIBRARY_SEMANTICS
    }


    with open(KNOWLEDGE/"semantics.json","w") as f:
        json.dump(
            output,
            f,
            indent=2
        )


    print("Created matlab_knowledge/semantics.json")


if __name__=="__main__":
    main()

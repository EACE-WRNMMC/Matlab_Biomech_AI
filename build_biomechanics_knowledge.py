import json
from pathlib import Path


OUT = Path("matlab_knowledge")


FUNCTION_ROLES = {

    # Motion capture

    "C3DtoTRC": {
        "category": "motion_capture_import",
        "description":
            "Converts C3D motion capture files into OpenSim TRC marker files."
    },

    "C3DtoMOT": {
        "category": "motion_capture_import",
        "description":
            "Converts force plate and motion capture data into OpenSim MOT format."
    },


    # Markers

    "MarkerPlacer": {
        "category": "marker_processing",
        "description":
            "Subject-specific OpenSim marker placement functions."
    },

    "generateVirtualMarkers_WR": {
        "category": "marker_processing",
        "description":
            "Creates virtual markers required for OpenSim scaling."
    },


    # Scaling

    "MasterScaleGenerator": {
        "category": "open_sim_scaling",
        "description":
            "Generates OpenSim scale setup and scaled models."
    },


    "OI_AdjustVirtualMarkersInModel": {
        "category": "open_sim_scaling",
        "description":
            "Adjusts virtual markers after OpenSim scaling for OI subjects."
    },


    "SFxO_AdjustVirtualMarkersInModel": {
        "category": "open_sim_scaling",
        "description":
            "Adjusts virtual markers after OpenSim scaling for SFxO subjects."
    },


    # IK

    "IK": {
        "category": "inverse_kinematics",
        "description":
            "Runs OpenSim inverse kinematics."
    },

    "InverseKinematicsTool": {
        "category": "inverse_kinematics",
        "description":
            "Configures and executes OpenSim IK."
    },


    # External loads

    "SH_ExtLoads": {
        "category": "external_loads",
        "description":
            "SpineHealth external loads generation. "
            "Creates OpenSim external load files from force plate data."
    },


    "OI_ExtLoads": {
        "category": "external_loads",
        "description":
            "OI external loads generation for OpenSim simulations."
    },


    "SFxO_ExtLoads": {
        "category": "external_loads",
        "description":
            "SFxO external loads generation for OpenSim simulations."
    },


    # Analysis

    "OI_FootPower": {
        "category": "analysis",
        "description":
            "Computes foot power metrics for OI subjects."
    },

    "SH_CTRL_FootPower": {
        "category": "analysis",
        "description":
            "Computes foot power metrics for SpineHealth CTRL subjects."
    }

}



PIPELINE_RELATIONSHIPS = {

    "motion_capture_import":
        [
            "marker_processing"
        ],

    "marker_processing":
        [
            "open_sim_scaling"
        ],

    "open_sim_scaling":
        [
            "inverse_kinematics"
        ],

    "inverse_kinematics":
        [
            "external_loads"
        ],

    "external_loads":
        [
            "analysis"
        ]
}



def main():

    data={
        "function_roles": FUNCTION_ROLES,
        "pipeline_dependencies": PIPELINE_RELATIONSHIPS
    }


    with open(
        OUT/"biomechanics_knowledge.json",
        "w"
    ) as f:
        json.dump(
            data,
            f,
            indent=2
        )


    print(
        "Saved matlab_knowledge/biomechanics_knowledge.json"
    )


if __name__=="__main__":
    main()

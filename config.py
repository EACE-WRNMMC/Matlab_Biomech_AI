from pathlib import Path


# MATLAB repository
ROOT = Path("/home/sparky/MatlabRepo/Raw")


# AI assistant repository
PROJECT_ROOT = Path("/home/sparky/matlab-ai-assistant")


# Knowledge database
KNOWLEDGE = PROJECT_ROOT / "matlab_knowledge"


# MATLAB projects
PROJECTS = {
    "OI": ROOT / "OI",
    "SFxO": ROOT / "SFxO",
    "SpineHealth": ROOT / "SpineHealth",
}


# External libraries
LIBRARIES = {
    "MoCapTools": ROOT / "MoCapTools",
    "MatlabStaticOptimization": ROOT / "MatlabStaticOptimization",
    "SlackMatlab": ROOT / "SlackMatlab",
    "OpenSim": ROOT / "OpenSim",
}

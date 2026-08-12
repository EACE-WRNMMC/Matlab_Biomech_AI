from pathlib import Path
import json
import re


ROOT = Path("/home/sparky/MatlabRepo/Raw")

KNOWLEDGE = Path("matlab_knowledge")



PROJECT_INFO = {

    "MatlabStaticOptimization": {
        "role": "static optimization library",
        "stage": "toolbox"
    },

    "MoCapTools": {
        "role": "OpenSim MATLAB API wrapper and biomechanics toolbox",
        "stage": "toolbox"
    },

    "OI": {
        "role": "biomechanics research project",
        "stage": "project"
    },

    "OpenSim": {
        "role": "OpenSim documentation and software reference",
        "stage": "documentation"
    },

    "SFxO": {
        "role": "biomechanics research project",
        "stage": "project"
    },

    "SlackMatlab": {
        "role": "MATLAB utility library",
        "stage": "toolbox"
    },

    "SpineHealth": {
        "role": "biomechanics research project",
        "stage": "project"
    }

}



def save_json(name,data):

    KNOWLEDGE.mkdir(
        exist_ok=True
    )

    with open(
        KNOWLEDGE/name,
        "w"
    ) as f:

        json.dump(
            data,
            f,
            indent=2
        )



def detect_stage(project,path):

    p=str(path).lower()


    if "analysis" in p:

        return "analysis"


    if "scripts" in p:

        return "subject_processing"


    if project in [
        "MoCapTools",
        "SlackMatlab",
        "MatlabStaticOptimization"
    ]:

        return "toolbox"


    if project=="OpenSim":

        return "documentation"


    return "unknown"




def extract_functions(text):

    functions=[]


    patterns=[

        r"function\s+(?:\[[^\]]*\]\s*=\s*)?([A-Za-z]\w*)",

        r"function\s+([A-Za-z]\w*)"

    ]


    for pattern in patterns:

        functions.extend(
            re.findall(
                pattern,
                text
            )
        )


    return list(
        set(functions)
    )




def extract_calls(text):

    ignore={

        "if",
        "for",
        "while",
        "switch",
        "case",
        "function",
        "end",
        "return"

    }


    calls=re.findall(
        r"\b([A-Za-z]\w*)\s*\(",
        text
    )


    return sorted(
        set(
            c for c in calls
            if c not in ignore
        )
    )




def extract_comments(text):

    comments=[]


    for line in text.splitlines():

        line=line.strip()


        if line.startswith("%"):

            comments.append(
                line[1:].strip()
            )


    return comments[:20]




def scan_file(file):

    relative=file.relative_to(ROOT)

    parts=relative.parts


    project=parts[0]


    try:

        text=file.read_text(
            errors="ignore"
        )

    except:

        text=""



    return {

        "file":str(relative),

        "project":project,

        "role":
            PROJECT_INFO.get(
                project,
                {}
            ).get(
                "role",
                "unknown"
            ),

        "stage":
            detect_stage(
                project,
                relative
            ),

        "access":
            "reference_only",

        "functions":
            extract_functions(
                text
            ),

        "calls":
            extract_calls(
                text
            ),

        "opensim_terms":
            [
                x for x in
                [
                    "Model",
                    "ScaleTool",
                    "IK",
                    "InverseDynamics",
                    "ExternalLoads",
                    "AnalyzeTool",
                    "StaticOptimization"
                ]
                if x in text
            ],

        "btk_usage":
            "btk" in text.lower(),

        "comments":
            extract_comments(
                text
            )

    }




def main():

    print(
        "Scanning MATLAB repository..."
    )


    files=[]

    functions=[]


    for file in ROOT.rglob("*.m"):

        data=scan_file(
            file
        )

        files.append(
            data
        )


        for fn in data["functions"]:

            functions.append(
                {
                    "function":fn,
                    "file":data["file"],
                    "project":data["project"],
                    "stage":data["stage"]
                }
            )



    repository_map={}


    for name,info in PROJECT_INFO.items():

        repository_map[name]=info



    save_json(
        "repository_map.json",
        repository_map
    )


    save_json(
        "matlab_files.json",
        files
    )


    save_json(
        "matlab_functions.json",
        functions
    )


    print(
        "Files indexed:",
        len(files)
    )


    print(
        "Functions indexed:",
        len(functions)
    )



if __name__=="__main__":

    main()

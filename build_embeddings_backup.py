from pathlib import Path
import json
import pickle


KNOWLEDGE = Path("matlab_knowledge")


# --------------------------------------------------
# LOADERS
# --------------------------------------------------

def load_json(name):

    path = KNOWLEDGE / name

    if not path.exists():
        return {}

    with open(path) as f:
        return json.load(f)



# --------------------------------------------------
# DOCUMENT CREATION
# --------------------------------------------------

def create_file_documents():

    documents=[]

    files = load_json(
        "repository_files.json"
    )


    if not isinstance(files,list):
        return documents


    for f in files:

        project=f.get(
            "project",
            "unknown"
        )

        stage=f.get(
            "stage",
            "unknown"
        )


        priority="normal"


        if stage=="subject_processing":
            priority="high"

        elif stage=="analysis":
            priority="medium"

        elif project in [
            "MoCapTools",
            "MatlabStaticOptimization"
        ]:
            priority="medium"


        text=f"""

MATLAB ENGINEERING KNOWLEDGE

Project:
{project}

Pipeline stage:
{stage}

File:
{f.get("relative_path")}

Purpose:
MATLAB script or function used in {stage}

Defined functions:
{", ".join(f.get("functions",[]))}

Dependencies:
{", ".join(f.get("dependencies",[]))}

Comments:
{" ".join(f.get("comments",[]))}

This file belongs to the {project} MATLAB ecosystem.

"""


        documents.append(

            {
                "type":
                    "matlab_file",

                "name":
                    f.get("relative_path"),

                "project":
                    project,

                "stage":
                    stage,

                "priority":
                    priority,

                "text":
                    text
            }

        )


    return documents



def create_function_documents():

    documents=[]


    functions=load_json(
        "functions.json"
    )


    if not isinstance(functions,list):
        return documents



    for f in functions:


        text=f"""

MATLAB FUNCTION

Function:
{f.get("function")}

File:
{f.get("file")}

Project:
{f.get("project")}

Reusable MATLAB function.

"""


        documents.append(

            {
                "type":
                    "function",

                "name":
                    f.get("function"),

                "project":
                    f.get("project"),

                "text":
                    text
            }

        )


    return documents



def create_opensim_documents():

    documents=[]


    examples=load_json(
        "opensim_examples.json"
    )


    if not isinstance(
        examples,
        list
    ):
        return documents



    for e in examples:


        text=f"""

OPENSIM MATLAB EXAMPLE

Example:
{json.dumps(e)}

OpenSim workflow reference.

"""


        documents.append(

            {
                "type":
                    "opensim_example",

                "name":
                    e.get("name"),

                "project":
                    "OpenSim",

                "text":
                    text
            }

        )


    return documents



# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    print(
        "Building engineering semantic index..."
    )


    from sentence_transformers import SentenceTransformer


    model = SentenceTransformer(
        "all-MiniLM-L6-v2"
    )


    documents=[]


    print(
        "Loading MATLAB files..."
    )

    documents.extend(
        create_file_documents()
    )


    print(
        "Loading functions..."
    )

    documents.extend(
        create_function_documents()
    )


    print(
        "Loading OpenSim references..."
    )

    documents.extend(
        create_opensim_documents()
    )


    print(
        "Documents:",
        len(documents)
    )


    texts=[
        d["text"]
        for d in documents
    ]


    print(
        "Generating embeddings..."
    )


    embeddings=model.encode(
        texts,
        show_progress_bar=True
    )


    output={

        "documents":
            documents,

        "embeddings":
            embeddings

    }


    outfile=KNOWLEDGE / "semantic_index.pkl"


    with open(
        outfile,
        "wb"
    ) as f:

        pickle.dump(
            output,
            f
        )


    print(
        "Saved:",
        outfile
    )



if __name__=="__main__":

    main()

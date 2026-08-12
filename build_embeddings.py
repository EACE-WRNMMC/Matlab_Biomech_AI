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
# CLEAN MATLAB METADATA
# --------------------------------------------------

def clean_functions(file_record):

    functions = file_record.get(
        "functions",
        []
    )


    if not isinstance(functions,list):

        functions=[]


    filename = Path(
        file_record.get(
            "relative_path",
            ""
        )
    ).stem


    # MATLAB convention:
    # primary function normally matches filename

    if filename:

        functions = [
            filename
        ] + functions



    bad_names = {

        "trialparams",
        "s",
        "ans",
        "data",
        "x",
        "y",
        "i",
        "j",
        "k",
        "tmp"

    }


    cleaned=[]


    for fn in functions:

        if not isinstance(fn,str):

            continue


        if fn in bad_names:

            continue


        if fn not in cleaned:

            cleaned.append(fn)



    return cleaned



# --------------------------------------------------
# FILE DOCUMENTS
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


        if project in [

            "SFxO",
            "OI",
            "SpineHealth"

        ]:

            priority="high"


        elif stage=="analysis":

            priority="medium"



        functions = clean_functions(
            f
        )


        calls = f.get(
            "calls",
            []
        )


        comments = f.get(
            "comments",
            []
        )


        if not isinstance(calls,list):

            calls=[]


        if not isinstance(comments,list):

            comments=[]



        text=f"""
MATLAB ENGINEERING KNOWLEDGE

Project:
{project}

Pipeline stage:
{stage}

File:
{f.get("relative_path")}

Defined MATLAB functions:
{", ".join(functions)}

Called MATLAB functions:
{", ".join(calls[:100])}

Engineering documentation:
{" ".join(comments[:50])}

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

                "functions":
                    functions,

                "calls":
                    calls,

                "text":
                    text

            }

        )



    return documents



# --------------------------------------------------
# FUNCTION DOCUMENTS
# --------------------------------------------------

def create_function_documents():

    documents=[]


    functions = load_json(
        "functions.json"
    )


    if not isinstance(functions,list):

        return documents



    for f in functions:


        text=f"""
MATLAB FUNCTION KNOWLEDGE

Function:
{f.get("function")}

File:
{f.get("file")}

Project:
{f.get("project")}

Pipeline stage:
{f.get("stage")}

Reusable MATLAB function in the engineering workflow.
"""


        documents.append(

            {

                "type":
                    "function",

                "name":
                    f.get("function"),

                "project":
                    f.get("project"),

                "stage":
                    f.get("stage"),

                "text":
                    text

            }

        )



    return documents



# --------------------------------------------------
# OPENSIM DOCUMENTS
# --------------------------------------------------

def create_opensim_documents():

    documents=[]


    examples = load_json(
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
        "Loading MATLAB functions..."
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



    outfile = KNOWLEDGE / "semantic_index.pkl"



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

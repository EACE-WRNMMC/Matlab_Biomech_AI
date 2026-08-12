from pathlib import Path
import json
import re

from config import ROOT, KNOWLEDGE, PROJECTS


def load_json(path):

    with open(path, "r") as f:
        return json.load(f)



def save_json(path, data):

    with open(path, "w") as f:
        json.dump(
            data,
            f,
            indent=2
        )



def extract_calls(text):

    return set(
        re.findall(
            r"\b([A-Za-z]\w*)\s*\(",
            text
        )
    )



def load_function_names():

    data = load_json(
        KNOWLEDGE /
        "functions.json"
    )


    names=set()


    for item in data:

        # handle possible formats
        if isinstance(item, str):

            names.add(item)


        elif isinstance(item, dict):

            for key in [
                "name",
                "function",
                "function_name"
            ]:

                if key in item:
                    names.add(
                        item[key]
                    )



    return names



def main():

    print(
        "Building MATLAB call graph..."
    )


    known = load_function_names()


    print(
        "Known functions:",
        len(known)
    )


    files={}
    edges=[]


    for project,path in PROJECTS.items():

        print(
            "Scanning",
            project
        )


        for file in path.rglob("*.m"):

            rel=str(
                file.relative_to(ROOT)
            )


            text=file.read_text(
                errors="ignore"
            )


            calls=extract_calls(text)


            files[rel]={

                "project":project,

                "calls":sorted(calls)

            }


            for c in calls:

                if c in known:

                    edges.append(
                        {
                            "source":rel,
                            "target":c
                        }
                    )



    output={

        "files":files,

        "functions":sorted(
            known
        ),

        "edges":edges

    }


    save_json(
        KNOWLEDGE /
        "call_graph.json",
        output
    )


    print()
    print(
        "Call graph built"
    )

    print(
        "Files:",
        len(files)
    )

    print(
        "Functions:",
        len(known)
    )

    print(
        "Edges:",
        len(edges)
    )



if __name__=="__main__":
    main()

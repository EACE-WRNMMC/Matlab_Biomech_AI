from pathlib import Path
import json
import re

from config import ROOT, KNOWLEDGE, PROJECTS, LIBRARIES


def load_json(path):

    with open(path, "r") as f:
        return json.load(f)



def save_json(path, data):

    with open(path, "w") as f:
        json.dump(data, f, indent=2)



def find_matlab_files(folder):

    return list(folder.rglob("*.m"))



def extract_functions(text):

    names=set()

    for m in re.finditer(
        r"\b([A-Za-z]\w*)\s*\(",
        text
    ):
        names.add(
            m.group(1)
        )

    return sorted(names)



def load_functions():

    path = KNOWLEDGE / "functions.json"

    print(
        "Loading:",
        path
    )

    return load_json(path)



def build_project(name, path, function_db):

    print()
    print("Building", name)


    files=[]

    functions=set()


    for file in find_matlab_files(path):

        rel=str(
            file.relative_to(ROOT)
        )


        text=file.read_text(
            errors="ignore"
        )


        calls=extract_functions(text)


        files.append(
            {
                "path": rel,
                "calls": calls
            }
        )


        functions.update(calls)



    output={

        "project": name,

        "files": files,

        "functions": sorted(functions)

    }


    save_json(
        KNOWLEDGE /
        "projects" /
        f"{name}.json",
        output
    )


    print(
        "Files:",
        len(files)
    )

    print(
        "Functions:",
        len(functions)
    )



def build_libraries():

    libs={}


    for name,path in LIBRARIES.items():

        if path.exists():

            libs[name]={
                "path":str(path),
                "files":len(
                    list(
                        path.rglob("*.m")
                    )
                )
            }


    save_json(
        KNOWLEDGE /
        "libraries.json",
        libs
    )



def main():

    print(
        "Building project knowledge..."
    )


    function_db=load_functions()


    for name,path in PROJECTS.items():

        build_project(
            name,
            path,
            function_db
        )


    print()
    print(
        "Building libraries..."
    )

    build_libraries()


    print()
    print("Complete")



if __name__=="__main__":
    main()

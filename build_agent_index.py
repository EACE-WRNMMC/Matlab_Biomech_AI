import json

from config import KNOWLEDGE



def load_json(path):

    with open(path,"r") as f:
        return json.load(f)



def save_json(path,data):

    with open(path,"w") as f:
        json.dump(
            data,
            f,
            indent=2
        )



def main():

    print(
        "Building AI agent index..."
    )


    functions=load_json(
        KNOWLEDGE /
        "functions.json"
    )


    graph=load_json(
        KNOWLEDGE /
        "call_graph.json"
    )


    projects={}

    project_dir=KNOWLEDGE / "projects"


    for p in project_dir.glob("*.json"):

        projects[p.stem]=load_json(p)



    index={

        "functions":functions,

        "files":graph["files"],

        "edges":graph["edges"],

        "projects":projects

    }


    save_json(
        KNOWLEDGE /
        "agent_index.json",
        index
    )


    print()
    print(
        "Agent index built"
    )

    print(
        "Functions:",
        len(functions)
    )

    print(
        "Files:",
        len(graph["files"])
    )

    print(
        "Projects:",
        len(projects)
    )



if __name__=="__main__":
    main()

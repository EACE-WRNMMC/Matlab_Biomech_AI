import json
from pathlib import Path


KNOWLEDGE = Path("matlab_knowledge")


def load_json(name):
    with open(KNOWLEDGE / name, "r") as f:
        return json.load(f)


def save_json(name, data):
    with open(KNOWLEDGE / name, "w") as f:
        json.dump(data, f, indent=2)


def normalize_name(path):
    return Path(path).stem


def main():

    print("Building workflow knowledge...")

    pipelines = load_json("pipeline_knowledge_v2.json")
    functions = load_json("functions.json")
    projects = load_json("projects.json")
    call_graph = load_json("call_graph.json")


    workflow_functions = {}
    files = {}
    relationships = []


    #
    # Add MATLAB functions
    #
    for f in functions:

        name = f.get("function")

        if not name:
            continue

        workflow_functions[name] = {
            "type": "function",
            "file": f.get("file"),
            "component": f.get("component")
        }


    #
    # Add script files as workflow nodes
    #
    for file_path in call_graph.get("files", []):

        name = normalize_name(file_path)

        files[file_path] = {
            "name": name,
            "type": "script"
        }

        if name not in workflow_functions:

            workflow_functions[name] = {
                "type": "script",
                "file": file_path
            }


    #
    # Build relationships
    #
    for edge in call_graph.get("edges", []):

        source = edge["source"]
        target = edge["target"]

        relationships.append(
            {
                "source": normalize_name(source),
                "target": target,
                "source_file": source
            }
        )


    #
    # Add reverse relationships
    #
    callers = {}

    for r in relationships:

        target = r["target"]

        callers.setdefault(target, [])

        callers[target].append(
            r["source"]
        )


    #
    # Attach callers/callees
    #
    for name in workflow_functions:

        workflow_functions[name]["called_by"] = callers.get(
            name,
            []
        )


    output = {

        "pipelines": pipelines,

        "functions": workflow_functions,

        "files": files,

        "relationships": relationships,

        "projects": projects

    }


    save_json(
        "workflow_knowledge.json",
        output
    )


    print()
    print("Workflow knowledge built")
    print("Pipelines:", len(pipelines))
    print("Functions:", len(workflow_functions))
    print("Files:", len(files))
    print("Relationships:", len(relationships))
    print("Saved: matlab_knowledge/workflow_knowledge.json")


if __name__ == "__main__":
    main()

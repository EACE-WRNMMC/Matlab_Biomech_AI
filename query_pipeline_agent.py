from pathlib import Path
import json
import sys


ROOT = Path("/home/sparky/MatlabRepo/Raw")

KNOWLEDGE = Path("matlab_knowledge")


def load_json(filename):

    with open(KNOWLEDGE / filename, "r") as f:
        return json.load(f)


def find_function(name, functions):

    matches = []

    for fname, info in functions.items():

        if fname.lower() == name.lower():

            matches.append(
                (fname, info)
            )

    return matches


def find_files_containing(name, functions):

    matches = []

    for fname, info in functions.items():

        file = info.get(
            "file",
            ""
        )

        if name.lower() in file.lower():

            matches.append(
                (fname, info)
            )

    return matches


def get_dependencies(name, call_graph):

    deps = []

    for edge in call_graph.get(
        "edges",
        []
    ):

        source = edge.get(
            "source",
            ""
        )

        target = edge.get(
            "target",
            ""
        )


        if name.lower() in source.lower():

            deps.append(
                target
            )

    return sorted(
        set(deps)
    )


def get_callers(name, call_graph):

    callers = []

    for edge in call_graph.get(
        "edges",
        []
    ):

        source = edge.get(
            "source",
            ""
        )

        target = edge.get(
            "target",
            ""
        )


        if target.lower() == name.lower():

            callers.append(
                source
            )


    return sorted(
        set(callers)
    )


def infer_stage(name, pipelines):

    stages = []

    text = name.lower()

    for pipeline in pipelines:

        for stage in pipeline.get(
            "workflow_stages",
            []
        ):

            if stage.lower() in text:

                stages.append(
                    stage
                )

    return list(
        set(stages)
    )


def main():

    if len(sys.argv) < 2:

        print(
            "Usage: python query_pipeline_agent.py FUNCTION"
        )

        return


    query = sys.argv[1]


    workflow = load_json(
        "workflow_knowledge.json"
    )

    call_graph = load_json(
        "call_graph.json"
    )


    functions = workflow.get(
        "functions",
        {}
    )

    pipelines = workflow.get(
        "pipelines",
        []
    )


    results = []


    results.extend(
        find_function(
            query,
            functions
        )
    )

    results.extend(
        find_files_containing(
            query,
            functions
        )
    )


    print()
    print("=" * 60)
    print(query)
    print("=" * 60)


    if not results:

        print("No results found")
        return


    seen = set()


    for name, info in results:

        if name in seen:
            continue

        seen.add(name)


        print()
        print("FUNCTION:")
        print(name)

        print(
            "File:"
        )

        print(
            " ",
            info.get(
                "file",
                ""
            )
        )


        if info.get(
            "project"
        ):

            print(
                "Project:",
                info["project"]
            )


        deps = get_dependencies(
            name,
            call_graph
        )

        if deps:

            print()
            print(
                "Calls:"
            )

            for d in deps:

                print(
                    " ->",
                    d
                )


        callers = get_callers(
            name,
            call_graph
        )


        if callers:

            print()
            print(
                "Called by:"
            )

            for c in callers:

                print(
                    " <-",
                    c
                )


if __name__ == "__main__":
    main()

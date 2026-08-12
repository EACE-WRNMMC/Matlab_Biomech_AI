from pathlib import Path
import json
import sys
import re


ROOT = Path("/home/sparky/MatlabRepo/Raw")

KNOWLEDGE = Path("matlab_knowledge")


def load_json(name):

    path = KNOWLEDGE / name

    if not path.exists():
        return {}

    with open(path) as f:
        return json.load(f)



def normalize(text):

    return re.sub(
        r"[^a-zA-Z0-9_]",
        "",
        str(text).lower()
    )



def find_relevant_files(query):

    results=[]

    workflow=load_json(
        "workflow_knowledge.json"
    )


    for name,data in workflow.get(
        "files",
        {}
    ).items():

        if normalize(query) in normalize(name):

            results.append(
                {
                    "file":name,
                    "data":data
                }
            )


    return results



def find_similar_scripts(query):

    results=[]

    db=load_json(
        "script_similarity.json"
    )


    for name,matches in db.items():

        if normalize(query) in normalize(name):

            results.extend(
                matches[:5]
            )


    return results



def find_dependencies(filename):

    graph=load_json(
        "call_graph.json"
    )


    deps=[]


    for e in graph.get(
        "edges",
        []
    ):

        if e.get("source")==filename:

            deps.append(
                e.get("target")
            )


    return deps



def find_pipeline_stage(query):

    workflow=load_json(
        "workflow_knowledge.json"
    )


    for name,data in workflow.get(
        "functions",
        {}
    ).items():

        if normalize(query)==normalize(name):

            return data.get(
                "stage",
                "unknown"
            )


    return "unknown"



def find_opensim_examples(query):

    results=[]

    examples=load_json(
        "opensim_examples.json"
    )


    if not isinstance(examples,list):
        return results


    for e in examples:

        if normalize(query) in normalize(
            json.dumps(e)
        ):

            results.append(
                e
            )


    return results[:5]



def build_prompt(request):

    files=find_relevant_files(
        request
    )

    similar=find_similar_scripts(
        request
    )


    print()
    print("="*80)
    print("MATLAB ENGINEERING REQUEST")
    print("="*80)
    print()


    print(
        "USER REQUEST:"
    )

    print(request)

    print()


    print(
        "PROJECT CONTEXT:"
    )

    print(
        "Repository:",
        ROOT
    )

    print()


    if files:

        print(
            "REFERENCE FILES:"
        )


        for f in files:

            print(
                "-",
                f["file"]
            )


            deps=find_dependencies(
                f["file"]
            )


            if deps:

                print(
                    "  Dependencies:"
                )

                for d in deps:

                    print(
                        "    ->",
                        d
                    )


        print()



    if similar:

        print(
            "SIMILAR EXISTING SCRIPTS:"
        )

        for s in similar:

            print(
                "-",
                s.get("file"),
                "similarity:",
                s.get("score")
            )

        print()



    opensim=find_opensim_examples(
        request
    )


    if opensim:

        print(
            "OPENSIM REFERENCES:"
        )

        for o in opensim:

            print(
                "-",
                o.get("name"),
                o.get("relative_path")
            )

        print()



    print(
        "IMPLEMENTATION GUIDANCE:"
    )

    print(
        """
Use the existing MATLAB repository conventions.

Prefer modifying or copying the closest existing workflow.

Maintain:
- existing function naming conventions
- project folder structure
- OpenSim workflow ordering
- existing helper function usage

Explain assumptions before generating code.
"""
    )



def main():

    if len(sys.argv)<2:

        print(
            "Usage: python generate_request.py REQUEST"
        )

        return


    request=" ".join(
        sys.argv[1:]
    )

    build_prompt(
        request
    )



if __name__=="__main__":

    main()

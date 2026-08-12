from pathlib import Path
import json
import sys


ROOT = Path("/home/sparky/MatlabRepo/Raw")

KNOWLEDGE = Path("matlab_knowledge")


def load_json(name):

    path = KNOWLEDGE / name

    if not path.exists():
        return {}

    with open(path) as f:
        return json.load(f)



def find_matches(query):

    results=[]

    q=query.lower()


    workflow=load_json(
        "workflow_knowledge.json"
    )


    # workflow functions

    for name,data in workflow.get(
        "functions",
        {}
    ).items():

        if q in name.lower():

            results.append(
                (
                    "function",
                    name,
                    data
                )
            )


    # workflow files

    for name,data in workflow.get(
        "files",
        {}
    ).items():

        if q in name.lower():

            results.append(
                (
                    "file",
                    name,
                    data
                )
            )


    # similarity

    sim=load_json(
        "script_similarity.json"
    )


    for name,matches in sim.items():

        if q in name.lower():

            results.append(
                (
                    "similar",
                    name,
                    matches
                )
            )


    return results



def find_calls(filename):

    graph=load_json(
        "call_graph.json"
    )

    edges=graph.get(
        "edges",
        []
    )

    calls=[]


    for e in edges:

        if e.get("source")==filename:

            calls.append(
                e.get("target")
            )


    return calls



def find_opensim(query):

    results=[]

    examples=load_json(
        "opensim_examples.json"
    )


    if isinstance(examples,list):

        for e in examples:

            text=str(e).lower()

            if query.lower() in text:

                results.append(e)


    return results[:5]



def build_context(query):

    print()
    print("="*70)
    print("ENGINEERING CONTEXT")
    print("="*70)
    print()


    print(
        "REQUEST:"
    )

    print(query)

    print()


    matches=find_matches(
        query
    )


    for kind,name,data in matches:


        print("-"*70)


        if kind=="file":

            print(
                "PRIMARY FILE:"
            )

            print(name)


            calls=find_calls(
                name
            )


            if calls:

                print()

                print(
                    "CALLS:"
                )

                for c in calls:

                    print(
                        "  ->",
                        c
                    )


        elif kind=="function":

            print(
                "FUNCTION:"
            )

            print(name)


            if isinstance(data,dict):

                if data.get("file"):

                    print(
                        "FILE:",
                        data["file"]
                    )


        elif kind=="similar":

            print(
                "SIMILAR SCRIPTS:"
            )

            print(name)


            for s in data[:5]:

                print(
                    "  ",
                    s["file"],
                    s["score"]
                )



    opensim=find_opensim(
        query
    )


    if opensim:

        print("-"*70)

        print(
            "OPENSIM REFERENCES:"
        )

        for o in opensim:

            print(
                o.get("name"),
                o.get("relative_path")
            )


    print()




def main():

    if len(sys.argv)<2:

        print(
            "Usage: python build_context.py QUERY"
        )

        return


    query=" ".join(
        sys.argv[1:]
    )

    build_context(
        query
    )



if __name__=="__main__":

    main()

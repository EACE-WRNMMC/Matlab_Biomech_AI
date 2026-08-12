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
        r"[^a-z0-9_]",
        "",
        str(text).lower()
    )



def score_match(query, text):

    q = normalize(query)
    t = normalize(text)

    if not q or not t:
        return 0

    score = 0

    if q == t:
        score += 100

    if q in t:
        score += 50

    for part in q.split("_"):

        if part and part in t:
            score += 10

    return score



# --------------------------------------------------
# MATLAB FUNCTIONS
# --------------------------------------------------

def search_functions(query):

    results=[]

    db=load_json(
        "functions.json"
    )

    if not isinstance(db,list):
        return results


    for f in db:

        name=f.get(
            "function",
            ""
        )

        score=score_match(
            query,
            name
        )

        if score:

            results.append(
                {
                    "type":"function",
                    "name":name,
                    "file":f.get("file"),
                    "score":score
                }
            )


    return results



# --------------------------------------------------
# PROJECTS
# --------------------------------------------------

def search_projects(query):

    results=[]

    db=load_json(
        "projects.json"
    )


    if isinstance(db,list):

        items=db

    elif isinstance(db,dict):

        items=db.values()

    else:

        items=[]


    for p in items:

        text=json.dumps(p)

        score=score_match(
            query,
            text
        )

        if score:

            results.append(
                {
                    "type":"project",
                    "name":p.get("name"),
                    "score":score
                }
            )


    return results



# --------------------------------------------------
# CALL GRAPH FILES
# --------------------------------------------------

def search_files(query):

    results=[]

    graph=load_json(
        "call_graph.json"
    )


    files=graph.get(
        "files",
        {}
    )


    if isinstance(files,dict):

        iterator=files.keys()

    else:

        iterator=files


    for f in iterator:

        score=score_match(
            query,
            f
        )

        if score:

            results.append(
                {
                    "type":"file",
                    "name":f,
                    "score":score
                }
            )


    return results



# --------------------------------------------------
# WORKFLOW KNOWLEDGE
# --------------------------------------------------

def search_workflows(query):

    results=[]

    db=load_json(
        "workflow_knowledge.json"
    )


    functions=db.get(
        "functions",
        {}
    )


    for name,data in functions.items():

        score=score_match(
            query,
            name
        )

        if score:

            results.append(
                {
                    "type":"workflow function",
                    "name":name,
                    "data":data,
                    "score":score
                }
            )


    files=db.get(
        "files",
        {}
    )


    for name,data in files.items():

        score=score_match(
            query,
            name
        )

        if score:

            results.append(
                {
                    "type":"workflow file",
                    "name":name,
                    "data":data,
                    "score":score
                }
            )


    return results



# --------------------------------------------------
# OPENSIM KNOWLEDGE
# --------------------------------------------------

def search_opensim(query):

    results=[]


    examples=load_json(
        "opensim_examples.json"
    )


    if isinstance(examples,list):

        for e in examples:

            score=score_match(
                query,
                json.dumps(e)
            )

            if score:

                results.append(
                    {
                        "type":"OpenSim example",
                        "name":e.get("name"),
                        "path":e.get("relative_path"),
                        "score":score
                    }
                )


    xml=load_json(
        "opensim_xml.json"
    )


    if isinstance(xml,list):

        for x in xml:

            score=score_match(
                query,
                json.dumps(x)
            )

            if score:

                results.append(
                    {
                        "type":"OpenSim XML",
                        "name":x.get("name"),
                        "path":x.get("relative_path"),
                        "tool":x.get("tool"),
                        "score":score
                    }
                )


    return results



# --------------------------------------------------
# SCRIPT SIMILARITY
# --------------------------------------------------

def search_similarity(query):

    results=[]

    db=load_json(
        "script_similarity.json"
    )


    if not isinstance(db,dict):
        return results


    for script,matches in db.items():

        score=score_match(
            query,
            script
        )

        if score:

            results.append(
                {
                    "type":"similar scripts",
                    "name":script,
                    "similar":matches,
                    "score":score
                }
            )


    return results



# --------------------------------------------------
# SEARCH ENGINE
# --------------------------------------------------

def run_search(query):

    results=[]

    results += search_similarity(query)

    results += search_workflows(query)

    results += search_functions(query)

    results += search_files(query)

    results += search_projects(query)

    results += search_opensim(query)


    results.sort(
        key=lambda x:x.get("score",0),
        reverse=True
    )


    return results[:20]



# --------------------------------------------------
# DISPLAY
# --------------------------------------------------

def main():

    if len(sys.argv)<2:

        print(
            "Usage: python matlab_assistant.py QUERY"
        )

        return


    query=" ".join(sys.argv[1:])


    print()
    print("="*60)
    print("MATLAB AI ASSISTANT")
    print("="*60)
    print()
    print("Query:",query)
    print()


    results=run_search(
        query
    )


    if not results:

        print(
            "No results found"
        )

        return



    for r in results:

        print("-"*60)

        print(
            "TYPE:",
            r.get("type")
        )

        print(
            "NAME:",
            r.get("name")
        )


        if r.get("file"):

            print(
                "FILE:",
                r["file"]
            )


        if r.get("path"):

            print(
                "PATH:",
                r["path"]
            )


        if r.get("tool"):

            print(
                "TOOL:",
                r["tool"]
            )


        if r.get("data"):

            data=r["data"]

            if "called_by" in data:

                print(
                    "Called by:"
                )

                for c in data["called_by"][:5]:

                    print(
                        "  ",
                        c
                    )


        if r.get("similar"):

            print()
            print(
                "Similar scripts:"
            )

            for s in r["similar"][:5]:

                print(
                    "  ",
                    s.get("file"),
                    s.get("score")
                )


        print()



if __name__=="__main__":
    main()

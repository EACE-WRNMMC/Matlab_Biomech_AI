from pathlib import Path
import json
import pickle
import sys
import re


ROOT = Path("/home/sparky/MatlabRepo/Raw")

KNOWLEDGE = Path("matlab_knowledge")


# ----------------------------------------------------
# LOADERS
# ----------------------------------------------------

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



# ----------------------------------------------------
# KEYWORD SEARCH
# ----------------------------------------------------

def keyword_search(query):

    results=[]

    q=normalize(query)


    workflow=load_json(
        "workflow_knowledge.json"
    )


    for name,data in workflow.get(
        "functions",
        {}
    ).items():

        if q in normalize(name):

            results.append(
                {
                    "source":
                    "workflow",

                    "name":
                    name,

                    "data":
                    data
                }
            )


    for name,data in workflow.get(
        "files",
        {}
    ).items():

        if q in normalize(name):

            results.append(
                {
                    "source":
                    "file",

                    "name":
                    name,

                    "data":
                    data
                }
            )


    return results



# ----------------------------------------------------
# SEMANTIC SEARCH
# ----------------------------------------------------

def semantic_search(query,limit=10):

    results=[]


    index_file = KNOWLEDGE / "semantic_index.pkl"


    if not index_file.exists():
        return results


    from sentence_transformers import SentenceTransformer
    from sklearn.metrics.pairwise import cosine_similarity


    model=SentenceTransformer(
        "all-MiniLM-L6-v2"
    )


    with open(index_file,"rb") as f:
        db=pickle.load(f)


    q=model.encode(
        [query]
    )


    scores=cosine_similarity(
        q,
        db["embeddings"]
    )[0]


    ranked=sorted(
        zip(
            scores,
            db["documents"]
        ),
        reverse=True
    )


    for score,doc in ranked[:limit]:

        results.append(
            {
                "source":
                "semantic",

                "score":
                float(score),

                "document":
                doc
            }
        )


    return results



# ----------------------------------------------------
# SIMILAR SCRIPTS
# ----------------------------------------------------

def similarity_search(query):

    results=[]


    db=load_json(
        "script_similarity.json"
    )


    for script,matches in db.items():

        if normalize(query) in normalize(script):

            results.append(
                {
                    "script":
                    script,

                    "matches":
                    matches[:5]
                }
            )


    return results



# ----------------------------------------------------
# CALL GRAPH
# ----------------------------------------------------

def get_dependencies(file):

    graph=load_json(
        "call_graph.json"
    )


    deps=[]


    for edge in graph.get(
        "edges",
        []
    ):

        if edge.get("source")==file:

            deps.append(
                edge.get("target")
            )


    return deps



# ----------------------------------------------------
# OPEN SIM
# ----------------------------------------------------

def opensim_search(query):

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



# ----------------------------------------------------
# BUILD ENGINEERING CONTEXT
# ----------------------------------------------------

def build_context(query):


    print()
    print("="*80)
    print("MATLAB / OPENSIM ENGINEERING ASSISTANT")
    print("="*80)

    print()
    print("REQUEST:")
    print(query)


    print()
    print("="*80)
    print("EXACT MATCHES")
    print("="*80)


    exact=keyword_search(query)


    for r in exact[:10]:

        print()
        print(
            r["name"]
        )


        if r["source"]=="file":

            deps=get_dependencies(
                r["name"]
            )

            if deps:

                print(
                    "Dependencies:"
                )

                for d in deps:

                    print(
                        "  ->",
                        d
                    )



    print()
    print("="*80)
    print("SIMILAR SCRIPTS")
    print("="*80)


    sims=similarity_search(query)


    for s in sims:

        print()
        print(
            s["script"]
        )

        for m in s["matches"]:

            print(
                "  ",
                m["file"],
                m["score"]
            )



    print()
    print("="*80)
    print("SEMANTICALLY RELATED")
    print("="*80)


    semantic=semantic_search(query)


    for r in semantic:

        print()

        print(
            round(r["score"],3),
            r["document"]["type"],
            r["document"]["name"]
        )



    print()
    print("="*80)
    print("OPENSIM REFERENCES")
    print("="*80)


    for o in opensim_search(query):

        print(
            o.get("name"),
            o.get("relative_path")
        )


    print()




def main():

    if len(sys.argv)<2:

        print(
            "Usage: python matlab_agent.py REQUEST"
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

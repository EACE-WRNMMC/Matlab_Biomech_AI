from pathlib import Path
import pickle
import sys
import argparse

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


KNOWLEDGE = Path("matlab_knowledge")

MODEL_NAME = "all-MiniLM-L6-v2"


# --------------------------------------------------
# LOAD INDEX
# --------------------------------------------------

def load_index():

    index_file = KNOWLEDGE / "semantic_index.pkl"

    if not index_file.exists():

        raise FileNotFoundError(
            f"Missing semantic index: {index_file}"
        )


    with open(index_file, "rb") as f:

        return pickle.load(f)



# --------------------------------------------------
# SEARCH
# --------------------------------------------------

def semantic_search(
    query,
    limit=10,
    project=None,
    stage=None
):

    model = SentenceTransformer(
        MODEL_NAME
    )


    db = load_index()


    query_embedding = model.encode(
        [query]
    )


    scores = cosine_similarity(
        query_embedding,
        db["embeddings"]
    )[0]


    ranked=[]


    for score,doc in zip(
        scores,
        db["documents"]
    ):


        # ------------------------------
        # FILTERS
        # ------------------------------

        if project:

            if doc.get("project") != project:

                continue


        if stage:

            if doc.get("stage") != stage:

                continue



        score=float(score)


# --------------------------------------------------
# Knowledge quality boost
# --------------------------------------------------

source = doc.get(
    "source",
    ""
)

if source == "opensim_documentation":
    boost += 0.10

elif source == "expert":
    boost += 0.12

elif source == "biomechanics":
    boost += 0.08

elif source == "matlab":
    boost += 0.05

elif source == "representative_example":
    boost += 0.03


if doc.get("generalizable"):
    boost += 0.03


# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

def summarize(doc):

    text = doc.get(
        "text",
        ""
    )


    lines=[]


    for line in text.splitlines():

        line=line.strip()


        if not line:
            continue


        if (
            "Purpose:" in line
            or
            "Defined functions:" in line
            or
            "Dependencies:" in line
            or
            "Comments:" in line
        ):

            lines.append(line)



    return "\n".join(lines[:4])



# --------------------------------------------------
# CLI
# --------------------------------------------------

def main():

    parser=argparse.ArgumentParser(
        description=
        "Semantic MATLAB engineering search"
    )


    parser.add_argument(
        "query",
        nargs="+"
    )


    parser.add_argument(
        "--project"
    )


    parser.add_argument(
        "--stage"
    )


    parser.add_argument(
        "--limit",
        type=int,
        default=10
    )


    args=parser.parse_args()



    query=" ".join(
        args.query
    )



    results=semantic_search(
        query,
        limit=args.limit,
        project=args.project,
        stage=args.stage
    )


    print("\nRESULTS:\n")


    for r in results:

        print("-"*70)

        print(
            "Score:",
            r["score"]
        )

        print(
            "Project:",
            r["project"]
        )

        print(
            "Stage:",
            r["stage"]
        )

        print(
            "Name:",
            r["name"]
        )

        print()

        print(
            r["summary"]
        )

        print()



if __name__=="__main__":

    main()

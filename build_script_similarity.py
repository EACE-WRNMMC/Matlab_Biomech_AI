from pathlib import Path
import json
import re
from collections import defaultdict


ROOT = Path("/home/sparky/MatlabRepo/Raw")

KNOWLEDGE = Path("matlab_knowledge")


def load_json(name):

    with open(KNOWLEDGE / name) as f:
        return json.load(f)



def normalize(text):

    return re.sub(
        r"[^a-z0-9_]",
        "",
        text.lower()
    )



def tokenize(text):

    text = normalize(text)

    parts = text.split("_")

    return set(
        p for p in parts
        if len(p)>2
    )



def jaccard(a,b):

    if not a or not b:
        return 0

    return len(a & b) / len(a | b)



def get_files():

    graph = load_json(
        "call_graph.json"
    )

    files = graph.get(
        "files",
        []
    )

    if isinstance(files,dict):

        return files


    result={}

    for f in files:

        if isinstance(f,str):

            result[f]={}

        else:

            result[
                f.get("file","")
            ]=f


    return result



def get_calls():

    graph=load_json(
        "call_graph.json"
    )

    edges=graph.get(
        "edges",
        []
    )


    calls=defaultdict(set)


    for e in edges:

        source=e.get(
            "source"
        )

        target=e.get(
            "target"
        )

        if source and target:

            calls[source].add(
                target
            )


    return calls



def file_features(path,calls):

    name_tokens=tokenize(
        path
    )

    call_tokens=tokenize(
        " ".join(
            calls.get(path,[])
        )
    )


    folder_tokens=tokenize(
        str(Path(path).parent)
    )


    return (
        name_tokens |
        call_tokens |
        folder_tokens
    )



def similarity(a,b):

    return jaccard(
        a,
        b
    )



def main():

    print(
        "Building script similarity..."
    )


    files=get_files()

    calls=get_calls()


    features={}


    for f in files:

        features[f]=file_features(
            f,
            calls
        )


    output={}


    file_list=list(features.keys())


    for i,a in enumerate(file_list):

        matches=[]

        for b in file_list[i+1:]:

            score=similarity(
                features[a],
                features[b]
            )


            if score >= 0.25:

                matches.append(
                    {
                        "file":b,
                        "score":round(
                            score,
                            3
                        )
                    }
                )


        if matches:

            matches.sort(
                key=lambda x:x["score"],
                reverse=True
            )

            output[a]=matches[:10]



    with open(
        KNOWLEDGE /
        "script_similarity.json",
        "w"
    ) as f:

        json.dump(
            output,
            f,
            indent=2
        )


    print()
    print(
        "Similarity built"
    )

    print(
        "Scripts:",
        len(output)
    )

    print(
        "Saved:",
        KNOWLEDGE /
        "script_similarity.json"
    )



if __name__=="__main__":
    main()

from pathlib import Path
import json
import sys
import re


KNOWLEDGE = Path("matlab_knowledge")


def tokenize(text):

    return set(
        re.findall(
            r"[a-zA-Z0-9_]+",
            str(text).lower()
        )
    )


def load_json(name):

    with open(KNOWLEDGE / name) as f:
        return json.load(f)



# -------------------------------------------------
# ENGINEERING SEMANTIC SEARCH
# -------------------------------------------------

def engineering_search(query):

    results=[]

    data = load_json(
        "engineering_semantics.json"
    )


    q = query.lower()


    project_hits=[]


    for project,info in data.items():

        project_score=0


        if project.lower() in q:
            project_score += 2


        if any(
            word in q
            for word in [
                "subject",
                "pipeline",
                "processing",
                "new"
            ]
        ):

            project_score += 1


        if project_score > 0:

            project_hits.append(
                (
                    project_score,
                    project,
                    info
                )
            )


    for _,project,info in sorted(
        project_hits,
        reverse=True
    ):


        results.append(
            {
                "type":
                    "engineering",

                "project":
                    project,

                "entry_scripts":
                    info.get(
                        "entry_scripts",
                        []
                    ),

                "stages":
                    detect_stages(
                        query,
                        info
                    ),

                "stage_files":
                    info.get(
                        "stages",
                        {}
                    )
            }
        )


    return results



def detect_stages(query,info):

    stages=[]

    q=query.lower()


    keywords={

        "marker_processing":
            [
                "marker",
                "virtual"
            ],

        "scaling":
            [
                "scale",
                "model"
            ],

        "inverse_kinematics":
            [
                "ik",
                "kinematic"
            ],

        "external_loads":
            [
                "force",
                "external",
                "grf",
                "load"
            ],

        "inverse_dynamics":
            [
                "id",
                "moment"
            ],

        "static_optimization":
            [
                "optimization",
                "static",
                "muscle"
            ],

        "analysis":
            [
                "analysis",
                "summary"
            ]

    }


    for stage,words in keywords.items():

        for w in words:

            if w in q:

                if stage in info.get(
                    "stages",
                    {}
                ):

                    stages.append(stage)

                break


    return stages



# -------------------------------------------------
# FILE SEARCH
# -------------------------------------------------

def score_match(query,text):

    qtokens=tokenize(query)
    ttokens=tokenize(text)


    if not qtokens:
        return 0


    return len(
        qtokens.intersection(ttokens)
    ) / len(qtokens)



def file_search(query):

    results=[]


    files=load_json(
        "matlab_files.json"
    )


    for f in files:

        searchable=" ".join(
            [
                f.get("file",""),
                f.get("project",""),
                f.get("role",""),
                f.get("stage",""),

                " ".join(
                    f.get(
                        "functions",
                        []
                    )
                ),

                " ".join(
                    f.get(
                        "calls",
                        []
                    )
                ),

                " ".join(
                    f.get(
                        "comments",
                        []
                    )
                )
            ]
        )


        score=score_match(
            query,
            searchable
        )


        if score>0:

            results.append(
                {
                    "score":score,
                    "file":f.get("file"),
                    "project":f.get("project"),
                    "stage":f.get("stage"),
                    "functions":
                        f.get(
                            "functions",
                            []
                        )
                }
            )


    return sorted(
        results,
        key=lambda x:x["score"],
        reverse=True
    )[:15]



# -------------------------------------------------
# MAIN QUERY
# -------------------------------------------------

def main():

    if len(sys.argv)<2:

        print(
            "Usage: python query_matlab_agent.py QUERY"
        )

        return


    query=" ".join(
        sys.argv[1:]
    )


    print()
    print("="*70)
    print(query)
    print("="*70)



    print()
    print(
        "ENGINEERING CONTEXT"
    )

    print("-"*70)


    eng=engineering_search(
        query
    )


    for e in eng:

        print()
        print(
            "Project:",
            e["project"]
        )


        if e["entry_scripts"]:

            print(
                "Entry scripts:"
            )

            for s in e["entry_scripts"][:5]:

                print(
                    "  ",
                    s
                )


        if e["stages"]:

            print(
                "Relevant stages:"
            )

            for s in e["stages"]:

                print(
                    "  ",
                    s
                )


                for f in e["stage_files"].get(
                    s,
                    []
                )[:3]:

                    print(
                        "      ",
                        f
                    )



    print()
    print(
        "FILE RESULTS"
    )

    print("-"*70)


    results=file_search(
        query
    )


    for r in results:

        print()

        print(
            "Score:",
            round(
                r["score"],
                3
            )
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
            "File:",
            r["file"]
        )

        if r["functions"]:

            print(
                "Functions:",
                ", ".join(
                    r["functions"][:5]
                )
            )



if __name__=="__main__":
    main()

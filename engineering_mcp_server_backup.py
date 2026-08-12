import json
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server

from mcp.types import (
    Tool,
    TextContent,
    ListToolsResult,
    CallToolResult,
)


KNOWLEDGE = Path("matlab_knowledge")


def load_json(name):

    with open(KNOWLEDGE / name) as f:
        return json.load(f)



def search_files(query):

    files = load_json(
        "matlab_files.json"
    )

    query_words = query.lower().split()

    scored=[]

    for f in files:

        text=" ".join(
            [
                str(f.get("file","")),
                str(f.get("project","")),
                str(f.get("role","")),
                str(f.get("stage","")),
                " ".join(f.get("functions",[])),
                " ".join(f.get("calls",[])),
                " ".join(f.get("comments",[])),
            ]
        ).lower()


        score=sum(
            w in text
            for w in query_words
        )

        if score:
            scored.append(
                (
                    score,
                    f
                )
            )


    scored.sort(
        key=lambda x:x[0],
        reverse=True
    )


    return [
        x[1]
        for x in scored[:10]
    ]



async def list_tools(context, params):

    return ListToolsResult(
        tools=[
            Tool(
                name="search_matlab_repository",
                description=(
                    "Search MATLAB repository files, "
                    "functions, projects, and workflows."
                ),
                inputSchema={
                    "type":"object",
                    "properties":{
                        "query":{
                            "type":"string"
                        }
                    },
                    "required":[
                        "query"
                    ]
                }
            ),

            Tool(
                name="get_project_pipeline",
                description=(
                    "Retrieve files belonging to an "
                    "engineering project."
                ),
                inputSchema={
                    "type":"object",
                    "properties":{
                        "project":{
                            "type":"string"
                        }
                    },
                    "required":[
                        "project"
                    ]
                }
            ),

            Tool(
                name="get_engineering_concept",
                description=(
                    "Retrieve engineering knowledge "
                    "concepts such as force processing "
                    "or static optimization."
                ),
                inputSchema={
                    "type":"object",
                    "properties":{
                        "concept":{
                            "type":"string"
                        }
                    },
                    "required":[
                        "concept"
                    ]
                }
            )
        ]
    )



async def call_tool(context, params):

    name=params.name
    args=params.arguments


    if name=="search_matlab_repository":

        results=search_files(
            args["query"]
        )

        text=[]

        for r in results:

            text.append(
                f"""
Project: {r.get('project')}
Stage: {r.get('stage')}
File: {r.get('file')}
Functions:
{', '.join(r.get('functions',[]))}
"""
            )


        return CallToolResult(
            content=[
                TextContent(
                    type="text",
                    text="\n".join(text)
                )
            ]
        )


    elif name=="get_project_pipeline":

        project=args["project"]

        path=(
            KNOWLEDGE /
            "projects" /
            f"{project}.json"
        )

        if not path.exists():

            text="Project not found"

        else:

            data=json.load(
                open(path)
            )

            text="\n".join(
                x["path"]
                for x in data["files"]
            )


        return CallToolResult(
            content=[
                TextContent(
                    type="text",
                    text=text
                )
            ]
        )


    elif name=="get_engineering_concept":

        graph=json.load(
            open(
                KNOWLEDGE /
                "engineering_graph.json"
            )
        )

        concept=args["concept"]

        text=json.dumps(
            graph["concepts"].get(
                concept,
                "Concept not found"
            ),
            indent=2
        )


        return CallToolResult(
            content=[
                TextContent(
                    type="text",
                    text=text
                )
            ]
        )



    return CallToolResult(
        content=[
            TextContent(
                type="text",
                text="Unknown tool"
            )
        ]
    )



server = Server(
    "engineering-matlab-knowledge",
    on_list_tools=list_tools,
    on_call_tool=call_tool,
    instructions=(
        "Engineering knowledge server for "
        "MATLAB biomechanics, OpenSim, "
        "SFxO, OI, and SpineHealth."
    )
)



async def main():

    async with stdio_server() as streams:

        await server.run(
            streams[0],
            streams[1],
            server.create_initialization_options()
        )



if __name__=="__main__":

    import asyncio

    asyncio.run(main())

import asyncio
import json
import sys
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent,
    ListToolsResult,
    CallToolResult,
)


# --------------------------------------------------
# Paths
# --------------------------------------------------

BASE = Path(
    "/home/sparky/matlab-ai-assistant"
)

KNOWLEDGE = BASE / "matlab_knowledge"

sys.path.append(
    str(BASE)
)


# --------------------------------------------------
# Semantic search import
# --------------------------------------------------

from semantic_query import semantic_search


# --------------------------------------------------
# Load knowledge
# --------------------------------------------------

with open(KNOWLEDGE / "workflow_knowledge.json") as f:
    WORKFLOW = json.load(f)

with open(KNOWLEDGE / "engineering_graph.json") as f:
    GRAPH = json.load(f)


# --------------------------------------------------
# Tool listing
# --------------------------------------------------

async def list_tools(ctx, params):

    return ListToolsResult(
        tools=[

            Tool(
                name="search_matlab_knowledge",
                description=(
                    "Keyword search MATLAB biomechanics "
                    "files, functions, and workflow stages."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string"
                        }
                    },
                    "required": [
                        "query"
                    ]
                }
            ),


            Tool(
                name="semantic_search_matlab",
                description=(
                    "Semantic search over MATLAB "
                    "engineering knowledge."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string"
                        }
                    },
                    "required": [
                        "query"
                    ]
                }
            ),


            Tool(
                name="trace_pipeline",
                description=(
                    "Trace biomechanics processing "
                    "pipeline for a project."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "project": {
                            "type": "string"
                        }
                    }
                }
            ),


            Tool(
                name="find_function",
                description=(
                    "Find MATLAB function location "
                    "and usage."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "function": {
                            "type": "string"
                        }
                    },
                    "required": [
                        "function"
                    ]
                }
            )

        ]
    )



# --------------------------------------------------
# Tool execution
# --------------------------------------------------

async def call_tool(ctx, params):

    name = params.name
    args = params.arguments or {}


    # ----------------------------------------------
    # Keyword search
    # ----------------------------------------------

    if name == "search_matlab_knowledge":

        query = args.get(
            "query",
            ""
        ).lower()


        results = []


        for file, data in WORKFLOW["files"].items():

            searchable = json.dumps(
                data
            ).lower()


            if any(
                word in searchable
                for word in query.split()
            ):
                results.append(
                    file
                )


        return CallToolResult(
            content=[
                TextContent(
                    type="text",
                    text=json.dumps(
                        results[:20],
                        indent=2
                    )
                )
            ]
        )



    # ----------------------------------------------
    # Semantic search
    # ----------------------------------------------

    if name == "semantic_search_matlab":

        query = args.get(
            "query",
            ""
        )


        results = semantic_search(
            query,
            limit=10
        )


        output = []


        for item in results:

            doc = item["document"]


            output.append(
                {
                    "score":
                        item["score"],

                    "type":
                        doc.get("type"),

                    "project":
                        doc.get("project"),

                    "stage":
                        doc.get("stage"),

                    "name":
                        doc.get("name"),

                    "text":
                        doc.get("text")
                }
            )


        return CallToolResult(
            content=[
                TextContent(
                    type="text",
                    text=json.dumps(
                        output,
                        indent=2
                    )
                )
            ]
        )



    # ----------------------------------------------
    # Pipeline trace
    # ----------------------------------------------

    if name == "trace_pipeline":

        project = args.get(
            "project",
            ""
        )


        output = []


        for pipeline in WORKFLOW["pipelines"]:

            if (
                not project
                or project in pipeline["projects"]
            ):

                output.append(
                    {
                        "pipeline":
                            pipeline["pipeline_name"],

                        "projects":
                            pipeline["projects"],

                        "stages":
                            pipeline["workflow_stages"],

                        "evidence":
                            pipeline["stage_evidence"]
                    }
                )


        return CallToolResult(
            content=[
                TextContent(
                    type="text",
                    text=json.dumps(
                        output,
                        indent=2
                    )
                )
            ]
        )



    # ----------------------------------------------
    # Function lookup
    # ----------------------------------------------

    if name == "find_function":

        fn = args.get(
            "function",
            ""
        )


        result = WORKFLOW["functions"].get(
            fn,
            {
                "error":
                    "Function not found"
            }
        )


        return CallToolResult(
            content=[
                TextContent(
                    type="text",
                    text=json.dumps(
                        result,
                        indent=2
                    )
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



# --------------------------------------------------
# MCP Server
# --------------------------------------------------

server = Server(
    "matlab-engineering-assistant",
    version="1.1",
    on_list_tools=list_tools,
    on_call_tool=call_tool,
)



# --------------------------------------------------
# Run
# --------------------------------------------------

async def main():

    async with stdio_server() as streams:

        await server.run(
            streams[0],
            streams[1],
            server.create_initialization_options()
        )


if __name__ == "__main__":

    asyncio.run(main())

import asyncio
import sys
import json

from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters


SERVER = StdioServerParameters(
    command="/home/sparky/matlab-ai-assistant/.venv/bin/python",
    args=[
        "/home/sparky/matlab-ai-assistant/engineering_mcp_server.py"
    ]
)


async def main():

    async with stdio_client(SERVER) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()


            tools = await session.list_tools()


            print("\nAVAILABLE TOOLS:\n")

            for t in tools.tools:
                print("-", t.name)


            if len(sys.argv) < 2:
                print(
                    "\nUsage:"
                    "\n python test_mcp_client.py TOOL ARG"
                )
                return


            tool_name = sys.argv[1]


            arguments = {}


            if tool_name == "trace_pipeline":

                if len(sys.argv) > 2:
                    arguments["project"] = sys.argv[2]


            elif tool_name == "search_matlab_knowledge":

                arguments["query"] = " ".join(
                    sys.argv[2:]
                )


            elif tool_name == "semantic_search_matlab":

                arguments["query"] = " ".join(
                    sys.argv[2:]
                )


            elif tool_name == "find_function":

                arguments["function"] = sys.argv[2]


            else:

                print(
                    "Unknown tool:",
                    tool_name
                )
                return



            result = await session.call_tool(
                tool_name,
                arguments
            )


            print("\nRESULT:\n")

            for item in result.content:

                print(item.text)



if __name__ == "__main__":

    asyncio.run(main())

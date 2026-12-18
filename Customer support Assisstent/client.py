import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():

    server_params = StdioServerParameters(
        command="python",
        args=["server.py"]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            # Initialize connection
            await session.initialize()

            # Get available tools
            tools = await session.list_tools()

            print("Available Tools:")

            for tool in tools.tools:
                print(tool.name)

            # Call add tool
            result = await session.call_tool(
                "multiply",
                arguments={"a": 100, "b": 200}
            )

            print("Result:", result.content)


asyncio.run(main())
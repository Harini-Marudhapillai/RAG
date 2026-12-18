from mcp.server.fastmcp import FastMCP

# Create MCP server
mcp = FastMCP("SimpleCalculator")

# Tool 1
@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b

# Tool 2
@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers"""
    return a * b

# Tool 3
@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Subtract two numbers"""
    return a - b

# Start MCP server
if __name__ == "__main__":
    mcp.run()
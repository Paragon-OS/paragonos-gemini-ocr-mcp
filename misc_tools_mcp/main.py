"""Main entry point for the Misc Tools MCP server."""

from mcp.server.fastmcp import FastMCP
from .tools.ocr.ocr_tools import register_ocr_tools
from .tools.notion.notion_tools import register_notion_tools


def main() -> None:
    """
    Initialize and run the MCP server with all registered tools.
    """
    # Create an MCP server
    mcp = FastMCP("Misc Tools")
    
    # Register OCR tools
    register_ocr_tools(mcp)
    
    # Register Notion tools
    register_notion_tools(mcp)
    
    # Run the server
    mcp.run()


if __name__ == "__main__":
    main()



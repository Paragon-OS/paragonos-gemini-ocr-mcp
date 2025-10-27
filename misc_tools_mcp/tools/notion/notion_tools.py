"""Notion site markdown extraction tools using Playwright."""

import platform
from mcp.server.fastmcp import FastMCP
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


def _read_notion_markdown_impl(url: str) -> str:
    """
    Internal implementation of markdown extraction from a Notion published site.
    
    Args:
        url: The Notion published site URL (notion.site).
        
    Returns:
        The extracted markdown content as a string.
    """
    # Validate URL
    if "notion.so" in url:
        return "Error: notion.so URLs are not supported. Please use notion.site published URLs only."
    
    if "notion.site" not in url:
        return "Error: Invalid URL. Only notion.site published URLs are supported."
    
    try:
        with sync_playwright() as p:
            # Launch browser in headless mode with additional args for clipboard access
            browser = p.chromium.launch(
                headless=True,
                args=['--enable-clipboard-api']
            )
            
            try:
                # Create a new browser context with clipboard permissions
                context = browser.new_context(
                    # Use desktop viewport to ensure proper layout
                    viewport={"width": 1920, "height": 1080},
                    permissions=["clipboard-read", "clipboard-write"]
                )
                
                # Create a new page
                page = context.new_page()
                
                # Navigate to the Notion page with timeout
                # Use domcontentloaded as networkidle can be too strict for Notion
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                
                # Wait for page to fully render (Notion can be slow to render)
                # Look for the main content area
                try:
                    page.wait_for_selector("div.notion-page-content", timeout=10000)
                except:
                    # If selector not found, just wait a bit
                    pass
                
                page.wait_for_timeout(3000)
                
                # Determine the correct modifier key based on OS
                system = platform.system()
                if system == "Darwin":  # macOS
                    modifier = "Meta"
                else:  # Windows/Linux
                    modifier = "Control"
                
                # Select all text on the page
                page.keyboard.press(f"{modifier}+KeyA")
                
                # Wait for selection to complete
                page.wait_for_timeout(500)
                
                # Copy the selected text
                page.keyboard.press(f"{modifier}+KeyC")
                
                # Wait for clipboard to be populated
                page.wait_for_timeout(500)
                
                # Get the clipboard content
                try:
                    # Try to get clipboard content using Playwright's evaluate
                    clipboard_content = page.evaluate("""
                        () => {
                            return new Promise((resolve) => {
                                navigator.clipboard.readText().then(
                                    text => resolve(text),
                                    err => resolve("")
                                );
                            });
                        }
                    """)
                    
                    if clipboard_content:
                        return clipboard_content
                    else:
                        # Fallback: try alternative clipboard access
                        return "Error: Could not read clipboard content. The page may not be fully loaded or accessible."
                        
                except Exception as e:
                    return f"Error reading clipboard: {str(e)}"
                    
            except PlaywrightTimeoutError:
                return "Error: Request timed out. The Notion page took too long to load."
            except Exception as e:
                return f"Error during page interaction: {str(e)}"
            finally:
                # Clean up browser resources
                browser.close()
                
    except Exception as e:
        return f"Error launching browser: {str(e)}"


def register_notion_tools(mcp: FastMCP) -> None:
    """
    Register Notion site markdown extraction tools with the MCP server.
    
    Args:
        mcp: The FastMCP server instance to register tools with.
    """
    
    @mcp.tool(title="Read Notion Site Markdown")
    def read_notion_markdown(notion_url: str) -> str:
        """
        Extracts markdown content from a Notion published site URL by simulating
        the select-all and copy action that Notion provides when you manually copy
        all content from a published page.

        Args:
            notion_url: The full URL of the Notion published site (must be notion.site, not notion.so).

        Returns:
            The extracted markdown content as a string.
            If an error occurs, returns an error message string.
            
        Raises:
            Note: Only notion.site URLs are supported. notion.so URLs will be rejected.
        """
        return _read_notion_markdown_impl(notion_url)


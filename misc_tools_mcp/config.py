"""Configuration management for the MCP server."""

import os
from typing import TYPE_CHECKING

from google import genai

if TYPE_CHECKING:
    from google.genai import Client


def get_gemini_api_key() -> str:
    """
    Get the Gemini API key from environment variable.
    
    Returns:
        The API key string.
        
    Raises:
        ValueError: If GEMINI_API_KEY environment variable is not set.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable not set.")
    return api_key


def get_gemini_model() -> str:
    """
    Get the Gemini model name from environment variable.
    
    Returns:
        The model name string, defaults to 'gemini-2.5-flash-preview-05-20'.
    """
    return os.getenv("GEMINI_MODEL", "gemini-2.5-flash-preview-05-20")


def get_gemini_client() -> "Client":
    """
    Create and return a configured Gemini client.
    
    Returns:
        Configured Gemini Client instance.
        
    Raises:
        ValueError: If GEMINI_API_KEY is not set.
    """
    api_key = get_gemini_api_key()
    return genai.Client(api_key=api_key)


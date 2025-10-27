"""OCR tools for extracting text from images using Google Gemini API."""

import os
import base64
from mcp.server.fastmcp import FastMCP
from google import genai

from ...config import get_gemini_client, get_gemini_model
from ...utils.image import get_image_mime_type, normalize_whitespace


def _ocr_image_base64_impl(base64_image: str) -> str:
    """
    Internal implementation of OCR on a base64 encoded image.
    """
    try:
        # Decode the base64 image string
        try:
            image_bytes = base64.b64decode(base64_image, validate=True)
        except base64.binascii.Error as e:
            raise ValueError(f"Invalid base64 string: {e}")

        # Determine MIME type dynamically using Pillow
        mime_type = get_image_mime_type(image_bytes)

        # Initialize Gemini client
        client = get_gemini_client()
        
        # Get model name
        model_name = get_gemini_model()

        # Prepare content for Gemini API
        contents = [
            genai.types.Part.from_text(text="Please perform image OCR. Do not add any extra commentary, just the extracted text."),
            genai.types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
        ]

        # Send to Gemini API for OCR
        response = client.models.generate_content(
            model=model_name,
            contents=contents
        )

        # Extract and return OCR text
        if response.candidates and response.candidates[0].content.parts:
            return response.candidates[0].content.parts[0].text
        else:
            return "No text found in the image."

    except Exception as e:
        return f"Error performing OCR: {str(e)}"


def register_ocr_tools(mcp: FastMCP) -> None:
    """
    Register OCR tools with the MCP server.
    
    Args:
        mcp: The FastMCP server instance to register tools with.
    """
    
    @mcp.tool(title="OCR Image (Base64)")
    def ocr_image_base64(base64_image: str) -> str:
        """
        Performs OCR on a base64 encoded image using the Google Gemini API.

        Args:
            base64_image: Base64-encoded string representing the image.

        Returns:
            Extracted text from the image as a string.
            If no text is found, returns "No text found in the image."
            If an error occurs, returns an error message string.
        """
        return _ocr_image_base64_impl(base64_image)


    @mcp.tool(title="OCR Image (File)")
    def ocr_image_file(image_file: str) -> str:
        """
        Performs OCR on an image file using the Google Gemini API.

        Args:
            image_file: Path to the image file (full path).

        Returns:
            Extracted text from the image as a string.
            If no text is found, returns "No text found in the image."
            If an error occurs, returns an error message string.
        """
        # open the image file
        original_path = image_file
        try:
            # Expand ~ to home directory if present
            image_file = os.path.expanduser(image_file)
            
            # Normalize the provided path
            normalized_path = normalize_whitespace(image_file)
            
            # First try the exact path provided
            if os.path.exists(image_file):
                path_to_use = image_file
            # Then try the normalized path
            elif os.path.exists(normalized_path):
                path_to_use = normalized_path
            else:
                # Search for files in the directory by comparing normalized names
                dir_path = os.path.dirname(image_file)
                filename = os.path.basename(image_file)
                normalized_filename = normalize_whitespace(filename)
                
                # List directory and find matching file
                try:
                    for f in os.listdir(dir_path):
                        if normalize_whitespace(f) == normalized_filename:
                            path_to_use = os.path.join(dir_path, f)
                            break
                    else:
                        raise FileNotFoundError(f"File not found: {image_file}")
                except OSError:
                    # Can't list directory, just use original path
                    path_to_use = image_file
            
            with open(path_to_use, "rb") as file:
                image_bytes = file.read()

            # Convert bytes to base64
            base64_image = base64.b64encode(image_bytes).decode('utf-8')

            # Call the OCR implementation
            return _ocr_image_base64_impl(base64_image)
        
        except FileNotFoundError:
            # Provide helpful error message
            return f"Error: The file '{original_path}' was not found. Please check the actual filename in the directory."
        except Exception as e:
            return f"Error: {str(e)}"


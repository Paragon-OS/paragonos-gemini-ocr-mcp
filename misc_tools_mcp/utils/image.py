"""Image processing utilities."""

import unicodedata
from PIL import Image as PILImage
import io


def normalize_whitespace(s: str) -> str:
    """
    Normalize Unicode whitespace characters in a string.
    
    Args:
        s: Input string to normalize.
        
    Returns:
        String with normalized whitespace.
    """
    s = unicodedata.normalize('NFC', s)
    return ''.join(' ' if unicodedata.category(char).startswith('Z') else char 
                  for char in s)


def get_image_mime_type(image_bytes: bytes) -> str:
    """
    Determine the MIME type of an image from its bytes.
    
    Args:
        image_bytes: Raw image data.
        
    Returns:
        MIME type string (e.g., 'image/png', 'image/jpeg').
        
    Raises:
        ValueError: If the image format cannot be determined or is unsupported.
    """
    image_stream = io.BytesIO(image_bytes)
    try:
        pil_image = PILImage.open(image_stream)
        
        # Check if the format is supported
        if pil_image.format is None:
            raise ValueError("Unable to determine image format")
        
        # Map PIL format to MIME type with fallback handling
        if pil_image.format in PILImage.MIME:
            mime_type = PILImage.MIME[pil_image.format]
        else:
            # Handle formats not in PIL.Image.MIME dictionary
            format_to_mime = {
                'WEBP': 'image/webp',
                'BMP': 'image/bmp',
                'TIFF': 'image/tiff',
                'ICO': 'image/x-icon'
            }
            mime_type = format_to_mime.get(pil_image.format, f'image/{pil_image.format.lower()}')
            
        return mime_type
            
    except (PILImage.UnidentifiedImageError, OSError) as e:
        raise ValueError(f"Invalid or unsupported image format: {e}")


"""Utility functions for creating slugs."""

import re
import unicodedata


def create_slug(text: str) -> str:
    """
    Create a URL-friendly slug from text.
    
    Args:
        text: The text to convert to a slug
        
    Returns:
        A URL-friendly slug
    """
    # Normalize unicode characters
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    
    # Convert to lowercase
    text = text.lower()
    
    # Replace spaces and special characters with hyphens
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[-\s]+", "-", text)
    
    # Remove leading/trailing hyphens
    text = text.strip("-")
    
    return text

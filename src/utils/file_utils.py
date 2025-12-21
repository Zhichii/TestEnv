"""
Utility functions for file operations
"""

import json
import os
from typing import Any, Optional


def load_json_file(filepath: str) -> Optional[Any]:
    """
    Load a JSON file safely.
    
    Args:
        filepath: Path to the JSON file
        
    Returns:
        Parsed JSON data or None if loading fails
    """
    if not os.path.exists(filepath):
        return None
    
    try:
        with open(filepath, "r", encoding="utf8") as fp:
            return json.load(fp)
    except Exception as e:
        # Backup corrupted file
        try:
            with open(filepath + ".broken", "w", encoding="utf8") as backup_fp:
                with open(filepath, "r", encoding="utf8") as original_fp:
                    backup_fp.write(original_fp.read())
        except:
            pass  # If backup fails, just continue
        
        print(f"Error loading {filepath}: {e}")
        return None


def save_json_file(filepath: str, data: Any) -> bool:
    """
    Save data to a JSON file safely.
    
    Args:
        filepath: Path to save the JSON file
        data: Data to save
        
    Returns:
        True if successful, False otherwise
    """
    try:
        with open(filepath, "w", encoding="utf8") as fp:
            json.dump(data, fp, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"Error saving {filepath}: {e}")
        return False
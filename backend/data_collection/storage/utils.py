"""
Storage helper functions.
"""

import re


def sanitize_filename(title: str) -> str:
    """
    Convert Wikipedia titles into filesystem-safe names.
    """

    title = title.replace(" ", "_")

    title = re.sub(r'[<>:"/\\\\|?*]', "_", title)

    return title
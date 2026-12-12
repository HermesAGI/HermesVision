"""Exact, read-only RGB change observation."""
from .delta import VERSION as __version__, compare, compare_files
__all__ = ["compare", "compare_files", "__version__"]

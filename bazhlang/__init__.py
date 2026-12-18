"""Bazh — a friendly, expressive programming language."""
__version__ = "0.1.0"

from .interpreter import BazhError, Interpreter

__all__ = ["BazhError", "Interpreter", "__version__"]

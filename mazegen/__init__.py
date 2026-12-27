"""Reusable maze-generation package.

The public API exposes :class:`MazeGenerator`; its generated grid uses the
four-bit wall representation defined in :mod:`mazegen.grid`.
"""

from mazegen.generator import MazeGenerator

__all__ = ["MazeGenerator"]

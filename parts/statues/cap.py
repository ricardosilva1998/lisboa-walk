# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""`import cap` first in a script that runs outside Blender: the project's memory guard, tools/guard.py (2 GB outside the queue, 8 GB through slot.py).
Not inside Blender: builds import these scripts too and may take more. parts/padrao and parts/docas import this file as well."""
import pathlib, sys
if 'bpy' not in sys.modules: sys.path.append(str(pathlib.Path(__file__).resolve().parents[2] / 'tools')); import guard

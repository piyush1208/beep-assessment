"""Vercel entry point. Same handler as server.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from server import Handler


class handler(Handler):  # Vercel looks for a top-level class named "handler"
    pass

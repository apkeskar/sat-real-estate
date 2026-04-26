"""
Root-level entry point for deployment platforms (Render, Railway, Fly.io).
Adds backend/ to sys.path so the FastAPI app can import its modules correctly.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from main import app  # noqa: F401 – re-exported for uvicorn

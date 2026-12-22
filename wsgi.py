import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import app  # noqa: F401 — WSGI entry point; `app` is used externally by gunicorn


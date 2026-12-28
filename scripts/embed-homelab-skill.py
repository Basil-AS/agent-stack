#!/usr/bin/env python3
"""Compatibility entry point; all embedded artifacts share one generator."""
from pathlib import Path
import runpy

runpy.run_path(str(Path(__file__).with_name("embed-installer.py")), run_name="__main__")

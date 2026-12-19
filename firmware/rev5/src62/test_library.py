"""Run the current Librarian integration test from the firmware test suite."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parents[3]/'web/tests/librarian.py'),run_name='__main__')

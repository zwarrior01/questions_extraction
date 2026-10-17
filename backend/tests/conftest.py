import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("sadhana_test_isolation", Path(__file__).with_name("isolation.py"))
_isolation = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_isolation)
_isolation.install()

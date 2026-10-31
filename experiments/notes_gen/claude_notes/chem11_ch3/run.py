"""Rebuild chapter 3 from session-authored topic modules. No external requests."""
from author import save
import importlib
save([n for mod in ("t31_34","t35","t36","t37chemical") for n in importlib.import_module(mod).NOTES])

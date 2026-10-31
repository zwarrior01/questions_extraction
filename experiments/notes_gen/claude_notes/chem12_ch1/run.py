"""Rebuild Solutions from the session-authored topic modules and freshly dumped sources."""
from author import save
import importlib
save([n for mod in ("t11_12","t13","t14","t15","t16","t17") for n in importlib.import_module(mod).NOTES])

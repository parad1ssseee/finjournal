"""Check Markdown links, YAML and required files at this checkpoint."""
import re
import subprocess
from pathlib import Path

import yaml

files = subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
for name in ("README.md", "docs/lab-01/README.md", "LICENSE"):
    assert name in files, name
for name in filter(None, files):
    p = Path(name)
    if p.suffix in (".yaml", ".yml"):
        yaml.safe_load(p.read_text(encoding="utf-8"))
    elif p.suffix == ".md":
        for link in re.findall(r"\]\(([^)]+)\)", p.read_text(encoding="utf-8")):
            if not link.startswith(("https://", "http://", "#")):
                assert (p.parent / link.split("#")[0]).exists(), (p, link)
print("Lab 01 documents OK")

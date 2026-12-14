"""Copy the top-level Markdown into docs/ for MkDocs (run before `mkdocs build`).

The repository keeps one copy of each document at the top level; symlinks
are avoided because some mounts that hold this repository do not allow them.
"""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = {"README.md": "index.md", "LITERATURE.md": "literature.md", "novelty.md": "novelty.md",
         "INTEGRATION.md": "integration.md", "VALIDATION.md": "validation.md", "proposal.md": "proposal.md"}

for src, dst in PAGES.items():
    shutil.copyfile(ROOT / src, ROOT / "docs" / dst)
shutil.copytree(ROOT / "figures", ROOT / "docs" / "figures", dirs_exist_ok=True)
print("docs/ refreshed")

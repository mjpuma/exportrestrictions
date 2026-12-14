"""Copy the top-level Markdown into docs/ for MkDocs (run before `mkdocs build`).

The repository keeps one copy of each document at the top level; symlinks
are avoided because some mounts that hold this repository do not allow them.
"""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = {
    "README.md": "index.md",
    "RATIONALE.md": "rationale.md",
    "EQUATIONS.md": "equations.md",
    "RESULTS.md": "results.md",
    "LITERATURE.md": "literature.md",
    "novelty.md": "novelty.md",
    "INTEGRATION.md": "integration.md",
    "VALIDATION.md": "validation.md",
    "proposal.md": "proposal.md",
    "reproduce.md": "reproduce.md",
}

for src, dst in PAGES.items():
    text = (ROOT / src).read_text(encoding="utf-8")
    if src == "README.md":
        # GitHub README uses docs/assets/; MkDocs pages live under docs/.
        text = text.replace('src="docs/assets/', 'src="assets/')
    (ROOT / "docs" / dst).write_text(text, encoding="utf-8")
for name in ("LICENSE", "LICENSE-CC-BY-4.0.md"):
    shutil.copyfile(ROOT / name, ROOT / "docs" / name)
shutil.copytree(ROOT / "figures", ROOT / "docs" / "figures", dirs_exist_ok=True)
assets = ROOT / "docs" / "assets"
assets.mkdir(parents=True, exist_ok=True)
for name in ("logo.jpg", "logo.png"):
    src = ROOT / "docs" / "assets" / name
    if src.exists() and name.endswith(".png"):
        continue
print("docs/ refreshed")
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
    "approach-nash.md": "approach-nash.md",
    "approach-qre.md": "approach-qre.md",
    "approach-levelk.md": "approach-levelk.md",
    "approach-learning.md": "approach-learning.md",
    "approach-contagion.md": "approach-contagion.md",
    "TYPOLOGY.md": "typology.md",
}

DOCS_LINK_FIXUPS = (
    ('src="docs/assets/', 'src="assets/'),
    ("](README.md", "](index.md"),
    ("](EQUATIONS.md", "](equations.md"),
    ("](RESULTS.md", "](results.md"),
    ("](TYPOLOGY.md", "](typology.md"),
    ("](LITERATURE.md", "](literature.md"),
)


def prepare_for_mkdocs(text: str, *, site_page: str) -> str:
    for old, new in DOCS_LINK_FIXUPS:
        text = text.replace(old, new)
    # MkDocs directory URLs serve nested pages at e.g. approach-qre/index.html;
    # images must be relative to that URL (../assets/), not docs/assets/ or assets/.
    if site_page != "index.md":
        text = text.replace('src="assets/', 'src="../assets/')
        text = text.replace('src="docs/assets/', 'src="../assets/')
        text = text.replace("](assets/", "](../assets/")
        text = text.replace("](docs/assets/", "](../assets/")
    return text


for src, dst in PAGES.items():
    text = prepare_for_mkdocs((ROOT / src).read_text(encoding="utf-8"), site_page=dst)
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
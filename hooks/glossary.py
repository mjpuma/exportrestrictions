"""
MkDocs hook: definition bubbles for economics and model terms.

Reads glossary.yml (repository root) and
  * marks the first use of each term in every section (h1/h2) of every page
    with <abbr class="cs-term">, which docs/javascripts/glossary.js turns into
    a bubble on hover, focus or tap;
  * fills the Glossary page (docs/glossary.md) from the same definitions;
  * writes data/glossary.json for the interactive pages, whose text is built
    in JavaScript.

Headings, links, code, maths and raw HTML blocks are left untouched.
"""

import json
import os
import re
import xml.etree.ElementTree as etree

import yaml
from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor

GLOSSARY_PAGE = "glossary.md"
# Pages left unmarked: the glossary itself, and the reference list (paper titles).
SKIP_PAGES = {GLOSSARY_PAGE, "references.md"}
PLACEHOLDER = "<!-- glossary -->"
SKIP_TAGS = {"a", "abbr", "code", "pre", "kbd", "script", "style", "svg", "math",
             "h1", "h2", "h3", "h4", "h5", "h6"}

_terms = []          # list of dicts from glossary.yml
_by_variant = {}     # lower-cased or exact variant -> term dict
_pattern = None
_groups = []
_active = True       # False while rendering the Glossary page itself


def _is_exact(variant):
    """Acronyms (two or more capitals) must match case; other variants ignore it."""
    return sum(c.isupper() for c in variant) >= 2


def _load(path):
    global _terms, _by_variant, _pattern, _groups
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    _groups = data["groups"]
    _terms = data["terms"]
    variants = []
    _by_variant = {}
    for t in _terms:
        for v in t["match"]:
            key = v if _is_exact(v) else v.lower()
            if key in _by_variant and _by_variant[key] is not t:
                raise ValueError(f"glossary.yml: '{v}' is listed under two terms")
            _by_variant[key] = t
            variants.append(v)
    variants.sort(key=len, reverse=True)
    alts = [re.escape(v) if _is_exact(v) else "(?i:" + re.escape(v) + ")" for v in variants]
    # Word boundaries that also treat hyphens and slashes as part of a word,
    # so "compensated" does not match inside "uncompensated" or "LA/AIDS".
    _pattern = re.compile(r"(?<![\w/-])(?:" + "|".join(alts) + r")(?![\w/-])")


def _lookup(text):
    return _by_variant.get(text) or _by_variant.get(text.lower())


class _Marker(Treeprocessor):
    def run(self, root):
        if not _active or _pattern is None:
            return
        self.seen = set()
        self._visit(root, skip=False)

    def _split(self, text):
        """Split text into a leading string and a list of new <abbr> elements
        (each carrying the text that follows it as its tail)."""
        out, pos, lead = [], 0, None
        for m in _pattern.finditer(text):
            t = _lookup(m.group(0))
            if t is None or t["key"] in self.seen:
                continue
            self.seen.add(t["key"])
            chunk = text[pos:m.start()]
            if lead is None:
                lead = chunk
            else:
                out[-1].tail = chunk
            el = etree.Element("abbr", {"class": "cs-term", "title": t["definition"],
                                        "data-term": t["key"], "tabindex": "0"})
            el.text = m.group(0)
            out.append(el)
            pos = m.end()
        if not out:
            return text, []
        out[-1].tail = text[pos:]
        return lead, out

    def _visit(self, el, skip):
        tag = el.tag if isinstance(el.tag, str) else ""
        if tag in ("h1", "h2"):
            self.seen = set()
        cls = el.get("class") or ""
        skip = skip or tag in SKIP_TAGS or "arithmatex" in cls
        if not skip and el.text:
            lead, new = self._split(el.text)
            if new:
                el.text = lead
                for i, n in enumerate(new):
                    el.insert(i, n)
        # The snapshot includes any <abbr> just inserted from el.text. Their
        # tails were already scanned, and only terms seen in this section can
        # remain in them, so scanning them again changes nothing.
        for child in list(el):
            self._visit(child, skip)
            if not skip and child.tail:
                lead, new = self._split(child.tail)
                if new:
                    child.tail = lead
                    idx = list(el).index(child)
                    for i, n in enumerate(new):
                        el.insert(idx + 1 + i, n)


class _GlossaryExtension(Extension):
    def extendMarkdown(self, md):
        # After inline patterns (priority 20), before prettify (10).
        md.treeprocessors.register(_Marker(md), "cs_glossary", 15)


def on_config(config, **kwargs):
    root = os.path.dirname(config.config_file_path)
    _load(os.path.join(root, "glossary.yml"))
    config.markdown_extensions.append(_GlossaryExtension())
    return config


def on_page_markdown(markdown, page, **kwargs):
    global _active
    _active = page.file.src_uri not in SKIP_PAGES
    if page.file.src_uri == GLOSSARY_PAGE and PLACEHOLDER in markdown:
        markdown = markdown.replace(PLACEHOLDER, _glossary_markdown())
    return markdown


def _glossary_markdown():
    parts = []
    for g in _groups:
        rows = sorted((t for t in _terms if t["group"] == g), key=lambda t: t["term"].lower())
        if not rows:
            continue
        parts.append(f"## {g}\n\n| Term | Meaning |\n|---|---|")
        for t in rows:
            see = f" [More]({t['see']})" if t.get("see") else ""
            definition = t["definition"].replace("|", "\\|")
            parts.append(f'| <span id="g-{t["key"]}"></span>**{t["term"]}** | {definition}{see} |')
        parts.append("")
    return "\n".join(parts)


def on_post_build(config, **kwargs):
    out = {t["key"]: {"term": t["term"], "definition": t["definition"]} for t in _terms}
    path = os.path.join(config.site_dir, "data", "glossary.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

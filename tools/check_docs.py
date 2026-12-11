#!/usr/bin/env python3
"""Check this project's inline Markdown links and language-page structure offline."""

import argparse
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r'!?\[([^\]\n]*)\]\(\s*(<[^>\n]*>|[^\s)]+)(?:\s+"[^"]*")?\s*\)')
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})(.*)$')


def visible_lines(source):
    """Keep line numbers while excluding fenced examples from link checks."""
    fence = None
    result = []
    for number, line in enumerate(source.splitlines(), 1):
        marker = FENCE.match(line)
        if fence is not None:
            if (marker and marker[1][0] == fence[0]
                    and len(marker[1]) >= len(fence) and not marker[2].strip()):
                fence = None
            continue
        if marker:
            fence = marker[1]
        else:
            result.append((number, line))
    return result, fence is not None


def anchors(path):
    found = set()
    counts = {}
    for _, line in visible_lines(path.read_text(encoding="utf-8"))[0]:
        match = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if not match:
            continue
        label = re.sub(r"\[([^]]+)\]\([^)]*\)", r"\1", match[1])
        label = re.sub(r"<[^>]*>", "", label)
        slug = re.sub(r"[^\w -]", "", label.lower()).replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        found.add(slug + ("-" + str(count) if count else ""))
    return found


def local_target(root, page, url):
    if url.scheme or url.netloc:
        prefix = "/xhosting-official/omarchy-system-monitor/blob/"
        if url.netloc == "github.com" and url.path.startswith(prefix):
            parts = url.path[len(prefix):].split("/", 1)
            if len(parts) == 2 and parts[0] == "main":
                return (root / unquote(parts[1])).resolve()
        return None
    return (page.parent / unquote(url.path)).resolve() if url.path else page


def check(root):
    root = root.resolve()
    errors = []
    documents = sorted(path for path in root.rglob("*.md") if ".git" not in path.relative_to(root).parts)
    headings = {path: anchors(path) for path in documents}
    version = ""
    manifest = root / "manifest.json"
    if manifest.is_file():
        try:
            version = json.loads(manifest.read_text())["version"]
        except (OSError, ValueError, KeyError, TypeError):
            errors.append("manifest.json: cannot read version for documentation checks")
    current_guides = {"README", "INSTALL", "FEATURES", "DEPENDENCIES", "SCREENSHOTS", "TESTING"}
    for path in documents:
        relative = path.relative_to(root)
        lines, unclosed = visible_lines(path.read_text(encoding="utf-8"))
        if unclosed:
            errors.append(f"{relative}: unclosed code fence")
        release = relative.parts[:2] == ("docs", "releases")
        hungarian = path.name.endswith(".hu.md")
        counterpart = path.with_name(path.name[:-6] + ".md") if hungarian else path.with_suffix(".hu.md")
        if not release and not counterpart.is_file():
            errors.append(f"{relative}: missing language counterpart {counterpart.name}")
        if not release and hungarian and counterpart.is_file():
            levels = lambda page: [len(match[1]) for _, text in visible_lines(page.read_text())[0]
                                   if (match := re.match(r"^ {0,3}(#{1,6})\s+", text))]
            if levels(path) != levels(counterpart):
                errors.append(f"{relative}: heading structure differs from language counterpart")
        base_name = path.name.replace(".hu.md", "").replace(".md", "")
        if version and not release and base_name in current_guides and version not in path.read_text()[:1500]:
            errors.append(f"{relative}: current version {version} missing near the top")
        if release:
            sections = [line.strip() for _, line in lines if line.startswith("## ")]
            if sections != ["## Magyar", "## English"]:
                errors.append(f"{relative}: expected complete Magyar and English sections in that order")
        switched = False
        section_hungarian = hungarian
        for number, line in lines:
            if release and line.strip() in ("## Magyar", "## English"):
                section_hungarian = line.strip() == "## Magyar"
            for label, raw in LINK.findall(line):
                url = urlsplit(raw.strip("<>"))
                target = local_target(root, path, url)
                if target is None:
                    continue
                if not target.is_relative_to(root) or not target.exists():
                    errors.append(f"{relative}:{number}: missing or outside-repository link: {raw}")
                    continue
                if url.fragment and target.suffix == ".md" and unquote(url.fragment) not in headings.get(target, set()):
                    errors.append(f"{relative}:{number}: missing section anchor: {raw}")
                if target.suffix != ".md":
                    continue
                if not release and target == counterpart:
                    expected = "English" if hungarian else "Magyar"
                    switched = switched or number <= 12
                    if not label.startswith(expected):
                        errors.append(f"{relative}:{number}: label the language switch {expected}")
                elif section_hungarian and not target.name.endswith(".hu.md") and target.with_suffix(".hu.md").is_file():
                    errors.append(f"{relative}:{number}: link to the Hungarian page: {raw}")
                elif not section_hungarian and target.name.endswith(".hu.md"):
                    errors.append(f"{relative}:{number}: link to the English page: {raw}")
        if not release and counterpart.is_file() and not switched:
            errors.append(f"{relative}: missing prominent language switch (first 12 lines)")
    return errors, len(documents)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    errors, count = check(args.root)
    for error in errors:
        print(error)
    if errors:
        return 1
    print(f'Documentation checks passed: {count} pages; local links/anchors, language switches, localized navigation and release sections.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

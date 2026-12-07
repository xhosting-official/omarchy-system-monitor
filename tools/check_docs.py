#!/usr/bin/env python3
"""Check this project's inline Markdown links and language-page structure offline."""

import argparse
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


def check(root):
    root = root.resolve()
    errors = []
    documents = sorted(path for path in root.rglob('*.md') if '.git' not in path.relative_to(root).parts)
    for path in documents:
        relative = path.relative_to(root)
        lines, unclosed = visible_lines(path.read_text(encoding='utf-8'))
        if unclosed:
            errors.append(f'{relative}: unclosed code fence')
        release = relative.parts[:2] == ('docs', 'releases')
        hungarian = path.name.endswith('.hu.md')
        counterpart = path.with_name(path.name[:-6] + '.md') if hungarian else path.with_suffix('.hu.md')
        if not release and not counterpart.is_file():
            errors.append(f'{relative}: missing language counterpart {counterpart.name}')
        if release:
            headings = [line.strip() for _, line in lines if line.startswith('## ')]
            if headings != ['## Magyar', '## English']:
                errors.append(f'{relative}: expected complete Magyar and English sections in that order')
        for number, line in lines:
            for label, raw in LINK.findall(line):
                url = urlsplit(raw.strip('<>'))
                if url.scheme or url.netloc or not url.path:
                    continue
                target = (path.parent / unquote(url.path)).resolve()
                if not target.is_relative_to(root) or not target.exists():
                    errors.append(f'{relative}:{number}: missing or outside-repository link: {raw}')
                    continue
                if release or target.suffix != '.md':
                    continue
                if target == counterpart:
                    expected = 'English' if hungarian else 'Magyar'
                    if not label.startswith(expected):
                        errors.append(f'{relative}:{number}: label the language switch {expected}')
                elif hungarian and not target.name.endswith('.hu.md') and target.with_suffix('.hu.md').is_file():
                    errors.append(f'{relative}:{number}: link to the Hungarian page: {raw}')
                elif not hungarian and target.name.endswith('.hu.md'):
                    errors.append(f'{relative}:{number}: link to the English page: {raw}')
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
    print(f'Documentation checks passed: {count} pages; local links, code fences and language structure.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

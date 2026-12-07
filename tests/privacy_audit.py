#!/usr/bin/env python3
"""Check release files and optional Git identities without printing matched private data."""

import argparse
from pathlib import Path
import re
import struct
import subprocess

ROOT=Path(__file__).resolve().parents[1]
PATTERNS={
    'absolute workstation home path':re.compile(r'/home/[A-Za-z0-9_.-]+/'),
    'GitHub/API credential':re.compile(r'(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{30,})'),
    'private key':re.compile(r'-----BEGIN (?:OPENSSH |RSA |EC |DSA )?PRIVATE KEY-----'),
    'email address':re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'),
    'IPv4 address':re.compile(r'(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])'),
}


def png_metadata(path):
    raw=path.read_bytes()
    if not raw.startswith(b'\x89PNG\r\n\x1a\n'): return ['invalid PNG']
    offset=8;result=[]
    while offset+12<=len(raw):
        length=struct.unpack('>I',raw[offset:offset+4])[0]
        kind=raw[offset+4:offset+8]
        if kind in (b'tEXt',b'zTXt',b'iTXt',b'eXIf'): result.append(kind.decode())
        offset+=length+12
    return result


def audit(root, history=False):
    problems=[]
    for path in root.rglob('*'):
        relative=path.relative_to(root)
        if '.git' in relative.parts or '__pycache__' in relative.parts or not path.is_file(): continue
        if path.suffix=='.png':
            for kind in png_metadata(path): problems.append((str(relative),'PNG metadata: '+kind))
            continue
        if path.suffix in ('.pyc','.pyo'): continue
        try: source=path.read_text()
        except UnicodeError:
            problems.append((str(relative),'unreviewed binary file'));continue
        for label,pattern in PATTERNS.items():
            for match in pattern.finditer(source):
                value=match.group()
                if label=='email address' and value=='git@github.com': continue
                if label=='email address' and value.endswith('@users.noreply.github.com'): continue
                if label=='IPv4 address' and value in ('127.0.0.1','0.0.0.0'): continue
                problems.append((str(relative),label));break
    if history:
        records=subprocess.check_output(['git','-C',str(root),'log','--all','--format=%ae%n%ce'],text=True).splitlines()
        if any(not email.endswith('@users.noreply.github.com') for email in records if email):
            problems.append(('.git history','personal/non-no-reply author identity'))
        tracked=subprocess.check_output(['git','-C',str(root),'ls-files'],text=True).splitlines()
        if any(any(part in ('.env','.aws','.ssh','backups','work') for part in Path(name).parts) for name in tracked):
            problems.append(('.git index','private runtime/configuration path tracked'))
    return sorted(set(problems))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    parser.add_argument('--git-history',action='store_true')
    args=parser.parse_args()
    problems=audit(args.root.resolve(),args.git_history)
    for path,reason in problems: print(f'{path}: {reason}')
    if problems: raise SystemExit(1)
    print('Release privacy checks passed: files, images'+(' and Git author metadata' if args.git_history else '')+'.')

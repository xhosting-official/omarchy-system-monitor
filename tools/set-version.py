#!/usr/bin/env python3
"""Keep the development and Omarchy Git-plugin manifests in sync."""
import json
from pathlib import Path
import re
import sys

root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'plugin/manifest.json').read_text())
version=sys.argv[1] if len(sys.argv)>1 else manifest['version']
if not re.fullmatch(r'(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)',version):
    raise SystemExit('Version must be three nonnegative integers: major.minor.patch')
manifest['version']=version
(root/'plugin/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
manifest['entryPoints']={key:'plugin/'+value for key,value in manifest['entryPoints'].items()}
(root/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')

#!/usr/bin/env python3
"""Read-only preflight checks with Hungarian/English, actionable reports."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

MINIMUMS = {'python3': (3,10,0), 'omarchy': (4,6,0), 'git': (2,0,0),
            'lsblk': (2,37,0), 'quickshell': (0,3,0), 'Qt': (6,8,0), 'smartctl': (7,0,0)}
PACKAGES = {'python3':'python','git':'git','lsblk':'util-linux','quickshell':'quickshell',
            'Qt':'qt6-base qt6-declarative','omarchy':'omarchy','jq':'jq',
            'hyprctl':'hyprland','btop':'btop','smartctl':'smartmontools',
            'systemctl':'systemd','nvidia-smi':'nvidia-utils','notify-send':'libnotify',
            'powerprofilesctl':'power-profiles-daemon','pkexec':'polkit','ryzenadj':'ryzenadj'}


def parse_version(text):
    match = re.search(r'(?<!\d)(\d+)\.(\d+)(?:\.(\d+))?', text)
    return tuple(int(part or 0) for part in match.groups()) if match else None


def output(args):
    try: return subprocess.check_output(args, stderr=subprocess.DEVNULL, timeout=4, text=True)[:8192]
    except (OSError, subprocess.SubprocessError): return ''


def command_path(name):
    # Runtime collectors use these fixed paths, so PATH aliases alone do not
    # satisfy their requirements.
    if name in ('python3','lsblk','smartctl','nvidia-smi','notify-send','powerprofilesctl','pkexec','ryzenadj'):
        path=Path('/usr/bin')/name
        return str(path) if path.is_file() and os.access(path, os.X_OK) else None
    return shutil.which(name)


def qt_versions():
    qtpath=next((str(p) for p in (Path('/usr/lib/qt6/bin/qtpaths'),Path('/usr/bin/qtpaths6')) if p.is_file()),None)
    base=parse_version(output([qtpath,'--qt-version'])) if qtpath else parse_version(output(['pacman','-Q','qt6-base']))
    return base,parse_version(output(['pacman','-Q','qt6-declarative']))


def inspect(component='core', require_smartctl=False):
    rows=[]
    def add(name, required=True, args=None, minimum=None):
        executable=command_path(name)
        detected=parse_version(output([executable]+args)) if executable and args else None
        ok=bool(executable) and (minimum is None or detected is not None and detected >= minimum)
        rows.append({'name':name,'required':required,'ok':ok,'version':detected,
                     'minimum':minimum,'package':PACKAGES.get(name,'omarchy')})
    add('python3',args=['--version'],minimum=MINIMUMS['python3'])
    for name in ('install','mkdir','cp','mv','date','dirname'):
        add(name)
        rows[-1]['package']='coreutils'
    if component in ('core','update','smart'):
        add('omarchy',args=['version'],minimum=MINIMUMS['omarchy'])
    if component in ('core','update'):
        for name in ('git','lsblk','quickshell'):
            add(name,args=['--version'],minimum=MINIMUMS[name])
        for name in ('omarchy-shell','hyprctl','jq','omarchy-launch-terminal','omarchy-launch-or-focus-tui'): add(name)
        qtversion,qmlversion=qt_versions()
        qt_ok=qtversion is not None and qmlversion is not None and min(qtversion,qmlversion)>=MINIMUMS['Qt']
        qt_reported=min(qtversion,qmlversion) if qtversion is not None and qmlversion is not None else None
        rows.append({'name':'Qt','required':True,'ok':qt_ok,'version':qt_reported,'minimum':MINIMUMS['Qt'],'package':PACKAGES['Qt']})
        add('btop',False)
        for optional in ('notify-send','powerprofilesctl','pkexec','ryzenadj'): add(optional,False)
        add('smartctl',False,args=['--version'],minimum=MINIMUMS['smartctl'])
        nvidia=False
        for p in Path('/sys/bus/pci/devices').glob('*/vendor'):
            try: nvidia=nvidia or (p.read_text().strip()=='0x10de' and (p.parent/'driver').resolve().name.startswith('nvidia'))
            except OSError: pass
        if nvidia: add('nvidia-smi',False)
        try:
            import ssl
            trust=ssl.create_default_context().cert_store_stats().get('x509_ca',0)>0
        except (ImportError,OSError): trust=False
        rows.append({'name':'HTTPS certificates','required':False,'ok':trust,'version':None,'minimum':None,'package':'ca-certificates'})
    if component in ('smart','power','thermal'): add('systemctl')
    if component=='thermal':
        add('pkexec')
        add('ryzenadj',False)
    if component=='smart': add('smartctl',require_smartctl,args=['--version'],minimum=MINIMUMS['smartctl'])
    return rows


def install_hint(row):
    if row['name']=='nvidia-smi':
        return ''
    if row['name']=='ryzenadj':
        return 'omarchy pkg aur add ryzenadj'
    if row['package']=='omarchy' or row['version'] and row['minimum'] and row['version']<row['minimum']:
        return 'omarchy update'
    return 'omarchy pkg add '+row['package']


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--component',choices=['core','update','smart','power','thermal'],default='core')
    parser.add_argument('--require-smartctl',action='store_true')
    parser.add_argument('--json',action='store_true')
    parser.add_argument('--language',choices=['hu','en'])
    args=parser.parse_args()
    try: preferred=(Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'omarchy/language').read_text().strip()
    except OSError: preferred=''
    language=args.language or ('hu' if (preferred or os.environ.get('LC_ALL') or os.environ.get('LC_MESSAGES') or os.environ.get('LANG','')).lower().startswith('hu') else 'en')
    rows=inspect(args.component,args.require_smartctl)
    good=all(row['ok'] or not row['required'] for row in rows)
    if args.json: print(json.dumps({'ok':good,'checks':rows},ensure_ascii=False))
    else:
        print('Függőségek ellenőrzése' if language=='hu' else 'Dependency checks')
        for row in rows:
            label='OK' if row['ok'] else ('HIÁNYZIK / TÚL RÉGI' if language=='hu' else 'MISSING / TOO OLD') if row['required'] else ('OPCIONÁLIS' if language=='hu' else 'OPTIONAL')
            detected='.'.join(map(str,row['version'])) if row['version'] else ''
            minimum=(' ≥ '+'.'.join(map(str,row['minimum']))) if row['minimum'] else ''
            print(f'[{label}] {row["name"]} {detected}{minimum}')
            if not row['ok']:
                hint=install_hint(row)
                if hint: print('  '+hint)
                else: print('  Az NVIDIA-eszköznek a telepített driverhez kell illeszkednie; az Omarchy driverkezelését használd.' if language=='hu' else '  NVIDIA tools must match the installed driver; use Omarchy driver management.')
        print(('A kötelező összetevők rendelkezésre állnak.' if good else 'A kötelező összetevőket pótolni vagy frissíteni kell; a telepítés leállt.') if language=='hu' else ('Required dependencies are ready.' if good else 'Install/update the required dependencies before continuing.'))
        if any(not row['ok'] and not row['required'] for row in rows):
            print('A választható összetevők hiánya nem akadályozza a telepítést.' if language=='hu' else 'Missing optional dependencies do not block installation.')
    raise SystemExit(0 if good else 1)


if __name__=='__main__': main()

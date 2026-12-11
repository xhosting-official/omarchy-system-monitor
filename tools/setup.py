#!/usr/bin/env python3
"""Consent-driven Omarchy setup. No third-party Python modules or shell evaluation."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys

import dependencies

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'plugin'))
from platform_state import thermal_state

ROOT = Path(__file__).resolve().parents[1]
SYS = Path('/sys')
PROC = Path('/proc')
MODULES = Path('/usr/lib/modules')
CONFIG = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'omarchy'
INSTALLED = CONFIG/'plugins/xhosting.system-monitor'
FEATURES = ('smart','power','thermal','btop','notifications')
OFFICIAL = {'python','coreutils','git','util-linux','quickshell','hyprland','jq','qt6-base',
            'qt6-declarative','ca-certificates','polkit','smartmontools','btop','libnotify','dkms','base-devel','yay'}
AUR = {'ryzenadj','ryzen_smu-dkms-git'}
ACTIVE_LANGUAGE = 'en'
MESSAGES = {
 'title': ('Omarchy System Monitor — setup','Omarchy rendszerfigyelő — telepítés'),
 'intro': ('Required packages are checked first. Extras are optional; existing choices are kept unless you explicitly change them.', 'Először a szükséges csomagokat ellenőrizzük. Az extrák választhatók; a meglévő beállítások csak kifejezett választásra változnak.'),
 'terminal': ('Open a terminal to use the wizard, or pass --yes for the required setup and --features for explicitly chosen extras.', 'A varázslóhoz nyiss terminált, vagy használd a --yes kapcsolót az alaptelepítéshez és a --features kapcsolót a kifejezetten választott extrákhoz.'),
 'root': ('Run ./install.sh as your normal desktop user. Only selected system helpers request administrator authorization.', 'A ./install.sh parancsot a szokásos asztali felhasználódként futtasd. Csak a kiválasztott rendszerszintű segédek kérnek rendszergazdai jóváhagyást.'),
 'ready': ('ready','elérhető'), 'add': ('will be added','telepítésre kijelölve'),
 'smart': ('Drive temperatures and SMART health (administrator authorization)', 'Meghajtóhőfokok és SMART-állapot (rendszergazdai jóváhagyás)'),
 'power': ('CPU power readings through RAPL (administrator authorization)', 'CPU-fogyasztás mérése RAPL-ból (rendszergazdai jóváhagyás)'),
 'thermal': ('CPU temperature target (administrator authorization; AMD may need AUR packages)', 'CPU-hőfokcél (rendszergazdai jóváhagyás; AMD-n AUR-csomag is kellhet)'),
 'btop': ('Detailed process monitor (btop)', 'Részletes folyamatfigyelő (btop)'),
 'notifications': ('Install notification support and enable monitor notifications', 'Értesítési támogatás telepítése és a rendszerfigyelő értesítéseinek bekapcsolása'),
 'choose': ('Add this extra?', 'Hozzáadod ezt az extrát?'),
 'plan': ('Installation plan','Telepítési terv'),
 'packages': ('Official packages','Hivatalos csomagok'),
 'aur': ('AUR community packages (built from community-maintained recipes)', 'AUR közösségi csomagok (közösségi összeállítási leírásból készülnek)'),
 'base': ('Install/update the bar widget and its update hook; briefly restart the Omarchy shell.', 'A sávelem és saját frissítési hook telepítése/frissítése; az Omarchy felülete röviden újraindul.'),
 'extras': ('Only the selected extras will be configured. The widget and unselected extras are kept.', 'Csak a kiválasztott extrák beállítása történik meg. A sávelem és a nem választott extrák megmaradnak.'),
 'confirm': ('Apply this plan?', 'Alkalmazod ezt a tervet?'),
 'yesno': (' [y/N]: ', ' [i/N]: '),
 'invalid': ('Enter yes or no.', 'Igennel vagy nemmel válaszolj.'),
 'interrupted': ('Setup was interrupted. Completed steps may remain; review the last output and rerun setup as needed.', 'A telepítés megszakadt. A már elvégzett lépések megmaradhatnak; nézd át az utolsó üzenetet, és szükség szerint futtasd újra.'),
 'cancel': ('Setup cancelled. No planned changes were applied.', 'A telepítés megszakítva. A tervezett módosítások nem történtek meg.'),
 'dry': ('Dry run: no packages, files, services or preferences were changed.', 'Próbaüzem: csomag, fájl, szolgáltatás és beállítás nem változott.'),
 'old': ('Some system components are too old or need repair. Run omarchy update, then start setup again:', 'Egyes rendszerösszetevők túl régiek vagy javításra szorulnak. Futtasd az omarchy update parancsot, majd indítsd újra a telepítőt:'),
 'missing': ('Required components are still missing. Widget installation was not started.', 'Még hiányoznak kötelező összetevők. A sávelem telepítése nem indult el.'),
 'installed': ('Setup finished. Open the monitor from the bar. Preferences → General → Install extras lets you add extras later.', 'A telepítés kész. A rendszerfigyelőt a sávból nyithatod meg. Később: Beállítások → Általános → Extrák telepítése.'),
 'refresh': ('Feature availability refreshes automatically (checked about every 10 seconds). Missing sensor data still depends on hardware and drivers.', 'Az extrák elérhetősége automatikusan frissül (ellenőrzés kb. 10 másodpercenként). Az érzékelőadatok továbbra is a hardvertől és az illesztőprogramtól függenek.'),
 'partial': ('The following requested steps need attention. Completed steps and existing settings were kept:', 'Az alábbi kért lépésekhez további teendő szükséges. A sikeres lépések és a meglévő beállítások megmaradtak:'),
 'failed': ('A step failed. Review the package-manager/service message above; rerun setup to retry. Installed packages are not automatically removed.', 'Egy lépés sikertelen. Nézd meg a fenti csomagkezelő-/szolgáltatáshibát; a telepítő újrafuttatható. A már telepített csomagokat nem távolítjuk el automatikusan.'),
 'unsupported': ('No supported hardware interface was detected; this extra will be skipped.', 'Nem található támogatott hardveres felület; ezt az extrát kihagyjuk.'),
 'notinstalled': ('Install the widget first with ./install.sh, then add extras.', 'Először telepítsd a sávelemet a ./install.sh paranccsal, utána hozzáadhatod az extrákat.'),
 'aurfailed': ('AUR installation failed; affected extras cannot be enabled.', 'Az AUR-telepítés sikertelen; az érintett extrák nem kapcsolhatók be.'),
 'module': ('Some AMD systems need the separate ryzen_smu kernel module from the AUR and matching kernel headers. Install it if target readback needs it? Kernel memory protection and Secure Boot settings stay unchanged.', 'Egyes AMD gépeken külön ryzen_smu kernelmodul és a futó kernelhez illő fejléc kell. Telepíted az AUR-ból, ha a célkiolvasáshoz szükséges? A kernel memóriavédelme és a Secure Boot beállítása nem változik.'),
 'modulehint': ('Retry: ./install.sh --extras --features thermal --with-smu. Module/kernel compatibility and Secure Boot signing may need separate attention.', 'Újrapróbálás: ./install.sh --extras --features thermal --with-smu. A modul/kernel kompatibilitása és a Secure Boot-aláírás külön teendőt igényelhet.'),
 'headers': ('Headers matching the running kernel are unavailable. No module was installed.', 'A futó kernelhez illő fejléc nem érhető el. Nem telepítettünk modult.'),
 'location': ('Git-managed installation requires the standard ~/.config location.', 'A Git-alapú telepítéshez a szokásos ~/.config hely szükséges.'),
 'origin': ('The installed directory belongs to another repository. It will not be replaced.', 'A telepítési könyvtár másik tárolóhoz tartozik. Nem cseréljük le.'),
 'none': ('No extras selected.', 'Nincs kijelölt extra.'),
 'help': ('Guided installation and optional features. Without a terminal, --yes approves only required setup and explicitly named features.', 'Végigvezetett telepítés és választható extrák. Terminál nélkül a --yes csak az alaptelepítést és a név szerint megadott extrákat hagyja jóvá.'),
}


def language_default():
    try: value=(CONFIG/'language').read_text().strip()
    except OSError: value=''
    value=value or os.environ.get('LC_ALL') or os.environ.get('LC_MESSAGES') or os.environ.get('LANG','en')
    return 'hu' if re.match(r'^hu(?:[_\-.]|$)',value,re.I) else 'en'


def message(key, language):
    return MESSAGES[key][language=='hu']


def command(args):
    subprocess.run([str(x) for x in args],check=True)


def confirm(prompt, language, approved=False):
    if approved: return True
    while True:
        value=input(prompt+message('yesno',language)).strip().casefold()
        if value in ('yes','y','igen','i'): return True
        if value in ('','no','n','nem'): return False
        print(message('invalid',language))


def package_plan(rows):
    packages=set(); blocked=[]
    for row in rows:
        if row['ok'] or not row['required'] and row['name']!='HTTPS certificates': continue
        if row.get('minimum') and row.get('version') is not None:
            blocked.append(row['name']); continue
        names=row['package'].split()
        if not names or not set(names)<=OFFICIAL:
            blocked.append(row['name']); continue
        packages.update(names)
    return sorted(packages),blocked


def install_packages(packages, aur=False):
    allowed=AUR if aur else OFFICIAL
    if not set(packages)<=allowed: raise ValueError('Package is not allowlisted')
    if packages: command(['omarchy','pkg',*(['aur'] if aur else []),'add',*sorted(set(packages))])


def package_installed(name):
    try:
        return subprocess.run(['pacman','-Q','--',name],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=False).returncode==0
    except OSError:
        return False


def aur_support():
    return [name for name in ('base-devel','yay') if not package_installed(name)]


def show_module_plan(language):
    headers=matching_headers()
    if not headers:
        print(message('headers',language))
        return False
    print(message('packages',language)+': '+', '.join(['dkms',headers,*aur_support()]))
    print(message('aur',language)+': ryzen_smu-dkms-git')
    return True


def thermal_vendor():
    try: info=(PROC/'cpuinfo').read_text()
    except OSError: return ''
    if re.search(r'^flags\s*:.*\bhypervisor\b',info,re.M): return ''
    if 'AuthenticAMD' in info and 'Ryzen' in info:
        known='AMD Ryzen 7 7840HS w/ Radeon 780M Graphics' in info
        for hw in (SYS/'class/hwmon').glob('hwmon*'):
            try:
                if (hw/'name').read_text().strip()=='k10temp':
                    for p in hw.glob('temp*_crit'):
                        if 50000<=int(p.read_text())<=125000: known=True
            except (OSError,ValueError): pass
        return 'amd' if known else ''
    if 'GenuineIntel' in info:
        readings=[]
        for hw in (SYS/'class/hwmon').glob('hwmon*'):
            try:
                if (hw/'name').read_text().strip()=='coretemp':
                    for p in hw.glob('temp*_crit'):
                        value=int(p.read_text())/1000
                        if 50<=value<=125: readings.append(value)
            except (OSError,ValueError): pass
        if not readings or min(readings)-50>63: return ''
        candidates=[]
        for p in (SYS/'bus/pci/devices').glob('*/tcc_offset_degree_celsius'):
            try:
                if (p.parent/'vendor').read_text().strip()=='0x8086' and (p.parent/'driver').resolve().name in ('proc_thermal','processor_thermal_device','processor_thermal_device_pci','processor_thermal_device_pci_legacy'): candidates.append(p)
            except OSError: pass
        return 'intel' if len(candidates)==1 else ''
    return ''


def power_supported():
    for path in (SYS/'class/powercap').glob('*rapl*'):
        try:
            name=(path/'name').read_text().strip()
            if (name=='core' or name.startswith('package-')) and (path/'energy_uj').is_file(): return True
        except OSError: pass
    return False


def helper_files(feature):
    library=Path('/usr/local/lib/omarchy-system-monitor');units=Path('/etc/systemd/system')
    if feature=='smart': return [(ROOT/'smart-reader.py',library/'smart-reader.py')]+[(ROOT/'systemd'/('omarchy-system-monitor-smart.'+suffix),units/('omarchy-system-monitor-smart.'+suffix)) for suffix in ('service','timer')]
    if feature=='power': return [(ROOT/'energy-reader.py',library/'energy-reader.py'),(ROOT/'systemd/omarchy-system-monitor-power.service',units/'omarchy-system-monitor-power.service')]
    return [(ROOT/'thermal-control.py',library/'thermal-control.py'),(ROOT/'thermal-launcher',Path('/usr/local/bin/omarchy-system-monitor-thermal')),(ROOT/'systemd/omarchy-system-monitor-thermal.service',units/'omarchy-system-monitor-thermal.service'),(ROOT/'systemd/org.xhosting.system-monitor.thermal.policy',Path('/usr/share/polkit-1/actions/org.xhosting.system-monitor.thermal.policy'))]


def helper_current(feature):
    try:
        for source,target in helper_files(feature):
            info=target.lstat()
            if not stat.S_ISREG(info.st_mode) or info.st_uid!=0 or info.st_mode&0o022 or source.read_bytes()!=target.read_bytes(): return False
            if target.name=='omarchy-system-monitor-thermal' and not info.st_mode&0o111: return False
        unit='omarchy-system-monitor-'+feature+('.timer' if feature=='smart' else '.service')
        return subprocess.run(['systemctl','is-active','--quiet',unit],check=False).returncode==0 and subprocess.run(['systemctl','is-enabled','--quiet',unit],check=False).returncode==0
    except OSError: return False


def thermal_ready():
    value = thermal_state()
    return value.get('status') == 'ready' and value.get('persistence_supported') is True


def matching_headers():
    release=os.uname().release
    if not re.fullmatch(r'[A-Za-z0-9._+\-]+',release): return None
    try: base=(MODULES/release/'pkgbase').read_text().strip()
    except OSError: return None
    return base+'-headers' if re.fullmatch(r'[a-z0-9][a-z0-9+_.\-]{0,80}',base) else None


def headers_ready():
    release=os.uname().release
    if not re.fullmatch(r'[A-Za-z0-9._+\-]+',release): return False
    try: return (MODULES/release/'build/include/config/kernel.release').read_text().strip()==release
    except OSError: return False


def install_smu(language):
    headers=matching_headers()
    if not headers: print(message('headers',language));return False
    # Header name comes only from the running kernel's local pkgbase file.
    command(['omarchy','pkg','add','dkms',headers,*aur_support()])
    if not headers_ready():
        print(message('headers',language))
        return False
    install_packages(['ryzen_smu-dkms-git'],aur=True)
    command(['sudo','--','/usr/bin/modprobe','ryzen_smu'])
    command(['sudo','--','/usr/bin/systemctl','restart','omarchy-system-monitor-thermal.service'])
    return thermal_ready()


def selected_features(value):
    if value is None: return None
    rows=value.split(',')
    if rows==['none']: return []
    if not rows or any(row not in FEATURES for row in rows): raise ValueError('Features: '+','.join(FEATURES)+',none')
    return list(dict.fromkeys(rows))


def validate_location(extras=False,local=False,check_remote=False):
    if not local and CONFIG!=Path.home()/'.config/omarchy': raise ValueError('location')
    if extras:
        try: manifest=json.loads((INSTALLED/'manifest.json').read_text())
        except (OSError,ValueError): raise ValueError('notinstalled') from None
        if not isinstance(manifest,dict) or manifest.get('id')!='xhosting.system-monitor': raise ValueError('notinstalled')
    if (INSTALLED/'.git').exists() and (check_remote or shutil.which('git')):
        remote=subprocess.check_output(['git','-C',str(INSTALLED),'remote','get-url','origin'],text=True).strip()
        if remote not in ('https://github.com/xhosting-official/omarchy-system-monitor.git','https://github.com/xhosting-official/omarchy-system-monitor','git@github.com:xhosting-official/omarchy-system-monitor.git'): raise ValueError('origin')


def main(argv=None):
    global ACTIVE_LANGUAGE
    language_parser=argparse.ArgumentParser(add_help=False)
    language_parser.add_argument('--language',choices=['hu','en'],default=language_default())
    language=language_parser.parse_known_args(argv)[0].language
    ACTIVE_LANGUAGE=language
    parser=argparse.ArgumentParser(prog='install.sh',description=message('help',language),add_help=False)
    if language=='hu':
        parser._positionals.title='Telepítési mód'
        parser._optionals.title='Kapcsolók'
    parser.add_argument('-h','--help',action='help',help='Súgó megjelenítése' if language=='hu' else 'Show help')
    parser.add_argument('mode',nargs='?',choices=['managed'],default='managed',help=argparse.SUPPRESS)
    parser.add_argument('--keep-open',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--language',choices=['hu','en'],default=language_default())
    parser.add_argument('--yes','-y',action='store_true',help='Alaptelepítés és név szerint választott extrák jóváhagyása' if language=='hu' else 'Approve required setup and explicitly selected features')
    parser.add_argument('--features',help='Vesszővel elválasztva: smart,power,thermal,btop,notifications; vagy none' if language=='hu' else 'Comma-separated smart,power,thermal,btop,notifications; or none')
    parser.add_argument('--extras',action='store_true',help='Extrák hozzáadása meglévő telepítéshez' if language=='hu' else 'Add extras to an existing installation')
    parser.add_argument('--with-smu',action='store_true',help='A külön AMD SMU-modul és kernelhez illő fejléc jóváhagyása' if language=='hu' else 'Explicitly approve the optional AMD SMU module and matching headers')
    parser.add_argument('--dry-run',action='store_true',help='Csak a terv megjelenítése, módosítás nélkül' if language=='hu' else 'Show the plan without changing anything')
    parser.add_argument('--local',action='store_true',help='Fejlesztői kézi másolat Git-alapú telepítés helyett' if language=='hu' else 'Development copy instead of Git-managed installation')
    args=parser.parse_args(argv);lang=args.language
    try: selected=selected_features(args.features)
    except ValueError as error: parser.error(str(error))
    if args.with_smu and selected is None: selected=['thermal']
    if args.extras and args.local: parser.error('--extras and --local cannot be combined')
    if args.with_smu and (selected is not None and 'thermal' not in selected): parser.error('--with-smu requires thermal')
    interactive=sys.stdin.isatty() and sys.stdout.isatty()
    print(message('title',lang));print(message('intro',lang))
    if not args.dry_run:
        if os.geteuid()==0: print(message('root',lang));return 1
        if not interactive and not args.yes: print(message('terminal',lang));return 2
        try: validate_location(args.extras,args.local)
        except ValueError as error: print(message(str(error),lang));return 1
    rows=dependencies.inspect('core')
    packages,blocked=package_plan(rows)
    if blocked:
        print(message('old',lang),' '.join(blocked))
        if not args.dry_run: return 1
    if selected is None:
        selected=[]
        if interactive and not args.yes and not args.dry_run:
            for feature in FEATURES:
                print('\n'+message(feature,lang))
                if confirm(message('choose',lang),lang): selected.append(feature)
    vendor=thermal_vendor() if 'thermal' in selected else ''
    skipped=[];aur=[]
    smart_row=next((row for row in rows if row['name']=='smartctl'),None)
    if 'smart' in selected and smart_row and not smart_row['ok'] and smart_row.get('version') is not None:
        print(message('old',lang),'smartctl');selected.remove('smart');skipped.append('smart')
    for feature in selected[:]:
        if feature=='thermal' and not vendor or feature=='power' and not power_supported():
            print(message(feature,lang)+': '+message('unsupported',lang));selected.remove(feature);skipped.append(feature)
    for feature,name,package in [('smart','smartctl','smartmontools'),('btop','btop','btop'),('notifications','notify-send','libnotify'),('thermal','pkexec','polkit')]:
        if feature in selected and not dependencies.command_path(name): packages.append(package)
    if 'thermal' in selected and vendor=='amd' and not dependencies.command_path('ryzenadj'): aur.append('ryzenadj')
    if aur: packages.extend(aur_support())
    packages=sorted(set(packages))
    print('\n'+message('plan',lang))
    if packages: print(message('packages',lang)+': '+', '.join(packages))
    if aur: print(message('aur',lang)+': '+', '.join(aur))
    print(message('extras' if args.extras else 'base',lang))
    if not selected: print(message('none',lang))
    for feature in selected: print(' • '+message(feature,lang))
    if args.with_smu:
        print(message('module',lang))
        if vendor=='amd': show_module_plan(lang)
    if args.dry_run:
        print(message('dry',lang));return 0
    if not confirm(message('confirm',lang),lang,args.yes): print(message('cancel',lang));return 130
    errors=list(skipped)
    try: install_packages(packages)
    except subprocess.CalledProcessError: errors.append('packages');print(message('failed',lang))
    verified=dependencies.inspect('core')
    if any(row['required'] and not row['ok'] for row in verified):
        print(message('missing',lang));return 1
    if any(row['name']=='HTTPS certificates' and not row['ok'] for row in verified): errors.append('HTTPS certificates')
    try: validate_location(args.extras,args.local,check_remote=True)
    except ValueError as error: print(message(str(error),lang));return 1
    if aur:
        try: install_packages(aur,aur=True)
        except subprocess.CalledProcessError: errors.append('ryzenadj');print(message('aurfailed',lang))
    if not args.extras:
        try: command(['/usr/bin/bash',ROOT/'tools/install-core.sh','--local' if args.local else 'managed',lang])
        except subprocess.CalledProcessError: print(message('failed',lang));return 1
    for feature in selected:
        try:
            if feature in ('smart','power','thermal'):
                if feature=='smart' and not dependencies.command_path('smartctl'): raise ValueError('smartmontools')
                if feature=='thermal' and (not dependencies.command_path('pkexec') or vendor=='amd' and not dependencies.command_path('ryzenadj')): raise ValueError('thermal')
                if not helper_current(feature): command(['sudo','--','/usr/bin/bash',ROOT/('install-'+feature+'.sh')])
                if feature=='thermal' and not thermal_ready():
                    try:
                        command(['sudo','--','/usr/local/bin/omarchy-system-monitor-thermal','status'])
                    except subprocess.CalledProcessError:
                        pass
                if feature=='thermal' and not thermal_ready():
                    smu=args.with_smu or (interactive and vendor=='amd' and show_module_plan(lang) and confirm(message('module',lang),lang))
                    if not (vendor=='amd' and smu and install_smu(lang)):
                        print(message('modulehint' if vendor=='amd' else 'unsupported',lang));raise ValueError('thermal')
            elif feature=='notifications':
                if not dependencies.command_path('notify-send'): raise ValueError('libnotify')
                command(['omarchy','bar','set','xhosting.system-monitor','alerts','true'])
            elif not dependencies.command_path('btop'): raise ValueError('btop')
            print(message(feature,lang)+': '+message('ready',lang))
        except (OSError,ValueError,subprocess.CalledProcessError): errors.append(feature);print(message('failed',lang))
    if errors:
        print(message('partial',lang))
        for error in sorted(set(errors)):
            print(' • '+(message(error,lang) if error in FEATURES else error))
        print(message('refresh',lang))
        return 1
    print('\n'+message('installed',lang));print(message('refresh',lang))
    return 0


if __name__=='__main__':
    try: raise SystemExit(main())
    except (KeyboardInterrupt,EOFError): print('\n'+message('interrupted',ACTIVE_LANGUAGE));raise SystemExit(130)
    except (OSError,subprocess.SubprocessError) as error: print(message('failed',ACTIVE_LANGUAGE)+' '+str(error),file=sys.stderr);raise SystemExit(1)

#!/usr/bin/env python3
"""Render language/theme/state combinations offscreen without touching the desktop."""

import argparse
import copy
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]


def fixtures():
    base = {
        'version': 1,
        'platform': {'profile':'performance','driver':'amd-pstate-epp','governor':'performance','epp':'performance',
                     'recent_thermal_events':None,'thermal_installed':True,
                     'capabilities':{'btop':True,'notifications':True,'smart':True,'thermal':True,'updates':True,'setup':True},
                     'thermal':{'status':'ready','current':80,'ceiling':95,'confirmed_at':0,'backend':'ryzenadj','persistence_supported':True,'saved_target':80}},
        'cpu': {'name':'Example 8-core CPU','usage':42,'temp':63,'ghz':3.7,'power':36,'core_power':24,
                'power_source':'RAPL · Package','physical_cores':8,'threads':16,
                'frequency_hz':3.7e9,'min_frequency_hz':419421000,'max_frequency_hz':5.2e9,
                'cores':[{'id':i,'usage':20+i*9,'frequency_hz':(3.0+i*.1)*1e9} for i in range(8)]},
        'memory': {'total':32*2**30,'used':12*2**30,'available':20*2**30,'usage':37.5,'swap_total':8*2**30,'swap_used':0},
        'gpus': [
            {'id':'0000:01:00.0','kind':'nvidia','vendor':'NVIDIA','name':'Example NVIDIA GPU','usage':35,'temp':48,'clock_mhz':1200,
             'memory_used':2*2**30,'memory_total':8*2**30,'power':42,'sleeping':False},
            {'id':'0000:06:00.0','kind':'amd','vendor':'AMD','name':'Example AMD GPU','usage':12,'temp':44,'clock_mhz':800,
             'memory_used':256*2**20,'memory_total':2*2**30,'power':36,'sleeping':False}],
        'disks': [
            {'name':'nvme0n1','model':'NVMe SSD','capacity':10**12,'temp':35,'mounted':True,'mounts':['/'],
             'used':200*2**30,'total':900*2**30,'free':700*2**30,'read':1024*600,'write':1024*40},
            {'name':'sda','model':'SATA HDD','capacity':4*10**12,'temp':32,'mounted':False,'mounts':[],
             'used':0,'total':0,'free':0,'read':0,'write':0}],
        'sensors':[{'chip':'acpitz','label':'temp1','temp':52}],
        'network':{'interfaces':[{'name':'eth0'}],'down':2*2**20,'up':200*1024}}
    states = {'live':base, 'loading':{}}
    states['missing']=copy.deepcopy(base)
    states['missing']['cpu'].update({'usage':None,'temp':None,'power':None,'core_power':None,'ghz':None,
                                   'frequency_hz':None,'min_frequency_hz':None,'max_frequency_hz':None,'cores':[]})
    states['missing']['gpus']=[]
    states['missing']['disks']=[]
    states['missing']['sensors']=[]
    states['sleeping']=copy.deepcopy(base)
    states['sleeping']['gpus'][0].update({'sleeping':True,'usage':0,'temp':None,'power':None,'clock_mhz':None})
    states['offline']=copy.deepcopy(base)
    states['offline']['network']={'interfaces':[],'down':0,'up':0}
    states['stale']=copy.deepcopy(base)
    states['many-gpus']=copy.deepcopy(base)
    for i, vendor in enumerate(['Intel','DRM']):
        gpu=copy.deepcopy(base['gpus'][1])
        gpu.update({'id':f'0000:0{i+2}:00.0','kind':vendor.lower(),'vendor':vendor,'name':f'Example {vendor} GPU','usage':20+i*10})
        states['many-gpus']['gpus'].append(gpu)
    states['language-menu']=copy.deepcopy(base)
    for name in ['updates-current','updates-error','updates-checking','updates-off']:
        states[name]=copy.deepcopy(base)
    for name in ['settings-general','settings-updates','settings-bar','settings-alerts','settings-history','thermal-ready','thermal-missing','thermal-busy','thermal-error','thermal-update','extras-missing-general','extras-missing-alerts','extras-missing-history','extras-missing-thermal','extras-missing-updates']:
        states[name]=copy.deepcopy(base)
    states['thermal-missing']['platform'].update(thermal_installed=False,thermal={'status':'unavailable'})
    states['thermal-update']['platform']['thermal']['persistence_supported']=False
    for name in ['extras-missing-general','extras-missing-alerts','extras-missing-history','extras-missing-thermal','extras-missing-updates']:
        states[name]['platform']['capabilities']={name:False for name in ('btop','notifications','smart','thermal','updates')}
        states[name]['platform']['capabilities']['setup']=True
    return states


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=None)
    parser.add_argument('--quick', action='store_true')
    args=parser.parse_args()
    output=(args.output or Path(tempfile.mkdtemp(prefix='system-monitor-visual-'))).resolve()
    output.mkdir(parents=True,exist_ok=True)
    frames=output/'frames';frames.mkdir(exist_ok=True)
    config=output/'config';config.mkdir(exist_ok=True)
    # Unix socket paths have a small length limit; keep this independent of a
    # potentially long checkout/output path and clean it when the run finishes.
    runtime=tempfile.TemporaryDirectory(prefix='osm-')
    omarchy=Path(os.environ.get('OMARCHY_PATH','/usr/share/omarchy'))
    for path in (omarchy/'shell').iterdir():
        if path.name=='shell.qml': continue
        link=config/path.name
        if not link.exists(): link.symlink_to(path,target_is_directory=path.is_dir())
    link=config/'Monitor'
    if not link.exists(): link.symlink_to(ROOT/'plugin',target_is_directory=True)
    registry=json.loads((ROOT/'plugin/locales.json').read_text())
    languages=['en','hu','ar','zh-CN'] if args.quick else list(registry)
    cases=[{'language':code,'expected':code,'theme':theme,'scenario':scenario}
           for code in languages for theme in ['system','light','dark'] for scenario in ['live','settings-general']]
    cases += [{'language':code,'expected':code,'theme':theme,'scenario':scenario}
              for code in ['en','hu','ar','zh-CN'] for theme in ['system','light','dark']
              for scenario in ['loading','missing','sleeping','offline','stale','many-gpus','language-menu',
                               'updates-current','updates-error','updates-checking','updates-off']]
    cases += [{'language':code,'expected':code,'theme':theme,'scenario':scenario}
              for code in ['en','hu','ar','zh-CN'] for theme in ['system','light','dark']
              for scenario in ['extras-missing-general','extras-missing-alerts','extras-missing-history','extras-missing-thermal','extras-missing-updates','settings-updates','settings-bar','settings-alerts','settings-history','thermal-ready','thermal-missing','thermal-busy','thermal-error','thermal-update']]
    cases += [{'language':'xx-YY','expected':'en','theme':'dark','scenario':'live'}]
    cases += [{'language':'system','system':code,'expected':expected,'theme':'dark','scenario':'live'}
              for code,expected in [('hu','hu'),('de','de'),('xx-YY','en')]]
    system_file=output/'system-language';system_file.write_text('hu\n')
    qml='''import QtQuick
import Quickshell
import qs.Commons as Commons
import "Monitor" as Monitor
import "Monitor/Preferences.js" as Preferences

ShellRoot {
  id: root
  property var cases: CASES
  property var fixtures: FIXTURES
  property int index: 0
  property int phase: 0
  property bool busy: false
  property var current: ({language: "en", expected: "en", theme: "dark", scenario: "live"})

  Monitor.Labels { id: check; preference: details.languageMode }
  FloatingWindow {
    implicitWidth: frame.width
    implicitHeight: frame.height
    color: details.backgroundColor
    Rectangle {
      id: frame
      width: 500
      height: details.implicitHeight + 36
      color: details.backgroundColor
      Monitor.PanelContent {
        id: details
        x: 18; y: 18; width: 464
        onLanguageRequested: function(code) { languageMode = code }
        onThemeRequested: function(mode) { themeMode = mode }
        onPreferenceRequested: function(key, value) { var p = Object.assign({}, preferences); p[key] = value; preferences = Preferences.normalize(p) }
      }
    }
  }
  function findPicker(item) {
    if (item.objectName === "languagePicker") return item
    var children = item.children || []
    for (var i = 0; i < children.length; i++) {
      var found = findPicker(children[i])
      if (found) return found
    }
    return null
  }
  function findSettings(item) {
    if (item.objectName === "monitorSettings") return item
    var children = item.children || []
    for (var i = 0; i < children.length; i++) {
      var found = findSettings(children[i])
      if (found) return found
    }
    return null
  }
  function history(snapshot) {
    var values = []
    for (var i = 0; i < 60; i++) {
      var point = {cpu: 20 + i % 23, down: 50000 + i % 17 * 3000, up: 10000 + i % 7 * 2000}
      var gpus = snapshot.gpus || []
      for (var j = 0; j < gpus.length; j++) point["gpu:" + gpus[j].id] = 10 + (i * (j + 1)) % 55
      values.push(point)
    }
    return values
  }
  Timer {
    interval: 60
    repeat: true
    running: true
    onTriggered: {
      if (root.busy) return
      if (root.index >= root.cases.length) {
        console.log("MATRIX_DONE " + root.index)
        Qt.quit()
        return
      }
      if (root.phase === 0) {
        var oldPicker = findPicker(details)
        if (oldPicker) oldPicker.popup.close()
        root.current = root.cases[root.index]
        if (root.current.system) console.log("MATRIX_SYSTEM " + root.current.system)
        details.languageMode = root.current.language
        details.themeMode = root.current.theme
        details.snapshot = root.fixtures[root.current.scenario]
        details.history = root.current.scenario === "loading" ? [] : root.history(details.snapshot)
        details.stale = root.current.scenario === "stale"
        details.automaticUpdates = root.current.scenario !== "updates-off"
        details.preferences = Preferences.normalize({historyMinutes:root.current.scenario === "settings-history" ? 60 : 2,alerts:true})
        details.thermalBusy = root.current.scenario === "thermal-busy"
        details.thermalResult = root.current.scenario === "thermal-error" ? "error" : ""
        var settings = findSettings(details)
        if (!settings) { console.log("MATRIX_ERROR no monitor settings");Qt.quit();return }
        details.settingsOpen = /^(settings-|thermal-|updates-|extras-missing-)/.test(root.current.scenario) || root.current.scenario === "language-menu"
        settings.section = root.current.scenario.indexOf("extras-missing-") === 0 ? root.current.scenario.replace("extras-missing-", "")
            : root.current.scenario.indexOf("thermal-") === 0 ? "thermal"
            : root.current.scenario.indexOf("updates-") === 0 ? "updates"
            : root.current.scenario.indexOf("settings-") === 0 ? root.current.scenario.replace("settings-","") : "general"
        var updateState = root.current.scenario.replace("updates-", "")
        details.updateStatus = ["current", "error", "checking"].indexOf(updateState) !== -1
          ? {status:updateState,available:false} : updateState === "off" ? {status:"unknown",available:false}
          : {status:"available",available:true,latest:"9.9.9"}
      }
      if (root.phase === 2 && root.current.scenario === "language-menu") {
        var picker = findPicker(details)
        if (!picker) { console.log("MATRIX_ERROR no language picker"); Qt.quit(); return }
        picker.popup.open()
      }
      if (root.phase === 4) {
        if (check.language !== root.current.expected || !check.t("title") || check.t("title") === "title") {
          console.log("MATRIX_ERROR language " + JSON.stringify(root.current) + " resolved=" + check.language)
          Qt.quit(); return
        }
        if (!details.implicitHeight || !frame.width || check.formatNumber(13.1, 1).indexOf("NaN") !== -1) {
          console.log("MATRIX_ERROR invalid geometry/number"); Qt.quit(); return
        }
        root.busy = true
        var filename = String(root.index).padStart(3,"0") + "_" + root.current.language + "_" + root.current.theme + "_" + root.current.scenario + ".png"
        frame.grabToImage(function(result) {
          if (!result.saveToFile(OUTPUT + "/frames/" + filename)) {
            console.log("MATRIX_ERROR saving " + filename); Qt.quit(); return
          }
          console.log("MATRIX_CASE " + JSON.stringify({file:filename,language:check.language,number:check.formatNumber(13.1,1),height:frame.height}))
          root.index++; root.phase=0; root.busy=false
        })
        return
      }
      root.phase++
    }
  }
}
'''
    qml=qml.replace('CASES',json.dumps(cases,ensure_ascii=False)).replace('FIXTURES',json.dumps(fixtures(),ensure_ascii=False)).replace('OUTPUT',json.dumps(str(output)))
    (config/'shell.qml').write_text(qml)
    env=os.environ.copy()
    env.update({'QT_QPA_PLATFORM':'offscreen','QT_QUICK_BACKEND':'software','QT_QPA_PLATFORMTHEME':'',
                'QT_STYLE_OVERRIDE':'','OMARCHY_LANGUAGE_FILE':str(system_file),'XDG_RUNTIME_DIR':runtime.name})
    process=subprocess.Popen(['quickshell','-p',str(config),'--no-color'],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    guard=threading.Timer(300,process.kill);guard.start()
    log=[];results=[];done=False
    try:
        for line in process.stdout:
            log.append(line)
            request=re.search(r'MATRIX_SYSTEM (\S+)',line)
            if request: system_file.write_text(request[1]+'\n')
            case=re.search(r'MATRIX_CASE (\{.*\})',line)
            if case:
                results.append(json.loads(case[1]))
                if len(results)%20==0: print(f'Rendered {len(results)}/{len(cases)} views',flush=True)
            if 'MATRIX_DONE ' in line: done=True
        process.wait()
    finally:
        guard.cancel()
        if process.poll() is None:
            process.kill();process.wait()
        runtime.cleanup()
    (output/'render.log').write_text(''.join(log))
    errors=[line.strip() for line in log if re.search(r'MATRIX_ERROR|ReferenceError|TypeError|ERROR|Unable to assign|Binding loop|Cannot assign',line)]
    report={'cases':len(cases),'rendered':len(results),'languages':len(languages),'themes':3,'errors':errors,'complete':done and len(results)==len(cases),'results':results}
    (output/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({key:value for key,value in report.items() if key!='results'},ensure_ascii=False),flush=True)
    print(f'Report: {output / "report.json"}',flush=True)
    if errors or not report['complete']: raise SystemExit(1)


if __name__=='__main__': main()

#!/usr/bin/env python3
"""Native QML preferences, history, late-line privacy and authorization guards."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory(prefix='osm-controls-') as name, tempfile.TemporaryDirectory(prefix='osm-') as runtime:
        directory=Path(name)
        for path in (Path('/usr/share/omarchy/shell')).iterdir():
            if path.name!='shell.qml': (directory/path.name).symlink_to(path,target_is_directory=path.is_dir())
        (directory/'Monitor').symlink_to(ROOT/'plugin',target_is_directory=True)
        settings=directory/'settings.json'
        initial={'bar':{'layout':{'right':[{'id':'xhosting.system-monitor','automaticUpdates':False,'alerts':False,'historyMinutes':2}]}}}
        changed={'bar':{'layout':{'right':[{'id':'xhosting.system-monitor','automaticUpdates':'false','alerts':'false','historyMinutes':'60','barCpu':'false','gpu':'0000:01:00.0'}]}}}
        settings.write_text(json.dumps(initial))
        qml='''import QtQuick
import Quickshell
import Quickshell.Io
import "Monitor" as Monitor
ShellRoot {
 id: root
 property int phase:0
 property int retries:0
 QtObject { id:host; property bool sessionLocked:false }
 Monitor.Service { id:service; shell:host; configurationPath:SETTINGS; collectionEnabled:false }
 FileView { id:writer; path:SETTINGS; atomicWrites:true; printErrors:false }
 function fail(message) { console.log("CONTROLS_ERROR " + message);Qt.quit() }
 Timer { interval:100;repeat:true;running:true;onTriggered:{
   if(++root.retries>60) {root.fail("timeout");return}
   if(root.phase===0) {
     if(service.preferences.historyMinutes!==2 || service.preferences.alerts) {root.fail("initial preferences");return}
     writer.setText(CHANGED);root.phase=1
   } else if(root.phase===1) {
     if(service.preferences.historyMinutes!==60) return
     if(service.preferences.barCpu || service.preferences.alerts || service.automaticUpdates || service.preferences.gpu!=="0000:01:00.0") {root.fail("saved CLI preferences");return}
     var sample={version:1,cpu:{usage:40},memory:{usage:20},network:{down:100,up:10},gpus:[],disks:[],platform:{thermal_installed:true,thermal:{status:"ready",ceiling:95}}}
     service.receive(JSON.stringify(sample))
     if(service.rawHistory.length!==1 || service.history.length!==60 || service.history[59].cpu!==40) {root.fail("history");return}
     service.setThermal("set",100)
     if(service.thermalBusy) {root.fail("out-of-range authorization");return}
     host.sessionLocked=true
     service.receive(JSON.stringify(sample))
     service.setThermal("set",75)
     if(service.rawHistory.length || service.noticeQueue.length || service.thermalBusy) {root.fail("lock privacy or authorization guard");return}
     console.log("CONTROLS_OK saved preferences, long history, late-line privacy and thermal guards; no hardware writes")
     Qt.quit()
   }
 }}
}
'''
        qml=qml.replace('SETTINGS',json.dumps(str(settings))).replace('CHANGED',json.dumps(json.dumps(changed)))
        (directory/'shell.qml').write_text(qml)
        env=dict(os.environ,QT_QPA_PLATFORM='offscreen',QT_QUICK_BACKEND='software',QT_QPA_PLATFORMTHEME='',QT_STYLE_OVERRIDE='',XDG_RUNTIME_DIR=runtime)
        result=subprocess.run(['quickshell','-p',str(directory),'--no-color'],env=env,capture_output=True,text=True,timeout=15)
        log=result.stdout+result.stderr
        if result.returncode or 'CONTROLS_OK' not in log or any(term in log for term in ('CONTROLS_ERROR','ReferenceError','TypeError','Binding loop')):
            print(log);raise SystemExit(1)
        print('Native controls integration passed: saved preferences, long history, lock privacy and thermal guards; no hardware writes.')


if __name__=='__main__':main()

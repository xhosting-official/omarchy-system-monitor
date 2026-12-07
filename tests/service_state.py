#!/usr/bin/env python3
"""Integration check: live preferences override a stale host snapshot; no network."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory(prefix='osm-service-') as name, tempfile.TemporaryDirectory(prefix='osm-') as runtime:
        directory=Path(name)
        for path in (Path(os.environ.get('OMARCHY_PATH','/usr/share/omarchy'))/'shell').iterdir():
            if path.name!='shell.qml':(directory/path.name).symlink_to(path,target_is_directory=path.is_dir())
        (directory/'Monitor').symlink_to(ROOT/'plugin',target_is_directory=True)
        settings=directory/'settings.json'
        off={'bar':{'layout':{'right':[{'id':'xhosting.system-monitor','automaticUpdates':False}]}}}
        on={'bar':{'layout':{'right':[{'id':'xhosting.system-monitor','automaticUpdates':True}]}}}
        settings.write_text(json.dumps(off))
        qml='''import QtQuick
import Quickshell
import Quickshell.Io
import "Monitor" as Monitor
ShellRoot {
 id: root
 property int phase: 0
 property int retries: 0
 QtObject { id: host; property bool sessionLocked:false; property var barConfig: ({layout:{right:[{id:"xhosting.system-monitor",automaticUpdates:true}]}}) }
 FileView { id: writer; path: SETTINGS; atomicWrites:true; printErrors:false }
 Monitor.Service { id: service; shell:host; configurationPath:SETTINGS }
 Timer { interval:250; repeat:true; running:true; onTriggered: {
   if (++root.retries>30) { console.log("SERVICE_ERROR preference timeout");Qt.quit();return }
   if(root.phase===0) {
     if(service.automaticUpdates) { console.log("SERVICE_ERROR stale initial host preference");Qt.quit();return }
     writer.setText(ON);root.phase=1
   } else if(root.phase===1) {
     if(!service.automaticUpdates) return
     host.sessionLocked=true;service.checkUpdates(true)
     if(service.updateStatus.status!=="unknown") {console.log("SERVICE_ERROR lock guard");Qt.quit();return}
     writer.setText(OFF);root.phase=2
   } else {
     if(service.automaticUpdates) return
     host.sessionLocked=false
     if(service.updateStatus.status!=="unknown") console.log("SERVICE_ERROR unexpected network check")
     else console.log("SERVICE_OK live saved preferences, stale facade and lock guard")
     Qt.quit()
   }
 }}
}
'''
        qml=qml.replace('SETTINGS',json.dumps(str(settings))).replace('ON',json.dumps(json.dumps(on))).replace('OFF',json.dumps(json.dumps(off)))
        (directory/'shell.qml').write_text(qml)
        env=os.environ.copy();env.update({'QT_QPA_PLATFORM':'offscreen','QT_QUICK_BACKEND':'software',
            'QT_QPA_PLATFORMTHEME':'','QT_STYLE_OVERRIDE':'','XDG_RUNTIME_DIR':runtime})
        result=subprocess.run(['quickshell','-p',str(directory),'--no-color'],env=env,capture_output=True,text=True,timeout=20)
        log=result.stdout+result.stderr
        if result.returncode or 'SERVICE_OK' not in log or any(term in log for term in ['SERVICE_ERROR','TypeError','ReferenceError','Binding loop']):
            print(log);raise SystemExit(1)
        print('Service integration passed: saved daily-check toggle, stale host facade and lock guard; no network requests.')


if __name__=='__main__':main()

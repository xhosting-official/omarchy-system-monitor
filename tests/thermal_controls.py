#!/usr/bin/env python3
"""Check discoverability, helper-version guard and picker signal without privileged calls."""
import os
from pathlib import Path
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]

def main():
 with tempfile.TemporaryDirectory(prefix='osm-thermal-ui-') as name,tempfile.TemporaryDirectory(prefix='osm-') as runtime:
  directory=Path(name)
  for p in Path('/usr/share/omarchy/shell').iterdir():
   if p.name!='shell.qml':(directory/p.name).symlink_to(p,target_is_directory=p.is_dir())
  (directory/'Monitor').symlink_to(ROOT/'plugin',target_is_directory=True)
  qml='''import QtQuick
import Quickshell
import "Monitor" as Monitor
ShellRoot {
 id:root
 property int phase:0
 property int received:0
 property int target:0
 function sample(support) { return {cpu:{usage:20,physical_cores:8,threads:16},memory:{usage:10},gpus:[],disks:[],network:{},platform:{thermal_installed:true,thermal:{status:"ready",current:80,ceiling:95,persistence_supported:support,saved_target:80}}} }
 function find(item,name) { if(item.objectName===name)return item;var children=item.children||[];for(var i=0;i<children.length;i++){var found=find(children[i],name);if(found)return found}return null }
 function fail(message){console.log("THERMAL_UI_ERROR "+message);Qt.quit()}
 FloatingWindow {visible:true;width:500;height:800
  Monitor.PanelContent {id:panel;width:464;languageMode:"hu";snapshot:root.sample(true);onThermalRequested:function(action,value){if(action==="set"){root.received++;root.target=value}}}
 }
 Timer {interval:200;repeat:true;running:true;onTriggered:{
  var controls=root.find(panel,"thermalSettings"),settings=root.find(panel,"monitorSettings"),apply=root.find(panel,"thermalApply"),picker=root.find(panel,"thermalPicker")
  if(!controls||!settings||!apply||!picker){root.fail("missing control");return}
  if(root.phase===0){
   if(settings.expanded||!controls.visible||!controls.ready||controls.mapToItem(panel,0,0).y>650){root.fail("hidden control");return}
   picker.activated(5);apply.clicked()
   if(root.received!==1||root.target!==75){root.fail("picker signal");return}
   panel.snapshot=root.sample(false);root.phase=1
  }else{
   if(controls.ready||apply.enabled){root.fail("old helper must not accept a save");return}
   console.log("THERMAL_UI_OK visible CPU controls, picker signal and old-helper guard");Qt.quit()
  }
 }}
}
'''
  (directory/'shell.qml').write_text(qml)
  env=dict(os.environ,QT_QPA_PLATFORM='offscreen',QT_QUICK_BACKEND='software',QT_QPA_PLATFORMTHEME='',QT_STYLE_OVERRIDE='',XDG_RUNTIME_DIR=runtime)
  result=subprocess.run(['quickshell','-p',str(directory),'--no-color'],env=env,capture_output=True,text=True,timeout=12)
  log=result.stdout+result.stderr
  if result.returncode or 'THERMAL_UI_OK' not in log or any(t in log for t in ('THERMAL_UI_ERROR','TypeError','ReferenceError','Binding loop')):
   print(log);raise SystemExit(1)
  print('Native thermal UI passed: direct CPU controls, picker signal and old-helper guard; no privileged calls.')

if __name__=='__main__':main()

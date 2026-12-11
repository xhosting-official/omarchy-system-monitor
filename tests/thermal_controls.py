#!/usr/bin/env python3
"""Check settings navigation, moved controls and safe signal routing without privileged calls."""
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
 property int checks:0
 property int updates:0
 property int toggles:0
 property int extras:0
 function sample(support) { return {cpu:{usage:20,physical_cores:8,threads:16},memory:{usage:10},gpus:[],disks:[],network:{},platform:{thermal_installed:true,capabilities:{btop:true,notifications:true,smart:true,thermal:true,updates:true,setup:true},thermal:{status:"ready",current:80,ceiling:95,persistence_supported:support,saved_target:80}}} }
 function find(item,name) { if(item.objectName===name)return item;var children=item.children||[];for(var i=0;i<children.length;i++){var found=find(children[i],name);if(found)return found}return null }
 function fail(message){console.log("THERMAL_UI_ERROR "+message);Qt.quit()}
 FloatingWindow {visible:true;width:500;height:800
  Monitor.PanelContent {id:panel;width:464;languageMode:"hu";snapshot:root.sample(true);onThermalRequested:function(action,value){if(action==="set"){root.received++;root.target=value}}
   onLanguageRequested:function(code){languageMode=code}
   onThemeRequested:function(mode){themeMode=mode}
   onExtrasRequested:root.extras++
   onCheckUpdatesRequested:root.checks++
   onUpdateRequested:root.updates++
   onAutomaticUpdatesRequested:function(enabled){automaticUpdates=enabled;root.toggles++}}
 }
 Timer {interval:200;repeat:true;running:true;onTriggered:{
  var controls=root.find(panel,"thermalSettings"),settings=root.find(panel,"monitorSettings"),apply=root.find(panel,"thermalApply"),picker=root.find(panel,"thermalPicker")
  if(!controls||!settings||!apply||!picker){root.fail("missing control");return}
  var metrics=root.find(panel,"metricsView"),appearance=root.find(panel,"appearanceSettings"),updates=root.find(panel,"updateSettings"),nav=root.find(panel,"settingsToggle"),version=root.find(panel,"versionLabel")
  if(root.phase===0){
   if(panel.settingsOpen||!metrics.visible||settings.visible||controls.visible||appearance.visible||updates.visible){root.fail("overview clutter");return}
   var visible=panel.children.filter(function(c){return c.visible&&c.height>0})
   if(visible[visible.length-1]!==version||!/^v[0-9]+[.][0-9]+[.][0-9]+$/.test(version.text)){root.fail("version-only footer");return}
   nav.clicked();root.phase=1
  }else if(root.phase===1){
   if(!settings.visible||metrics.visible||!appearance.visible||controls.visible||updates.visible){root.fail("general group visibility");return}
   var language=root.find(panel,"languagePicker"),dark=root.find(panel,"themeChoice_dark")
   var index=language.options.findIndex(function(row){return row.value==="en"})
   language.activated(index);dark.clicked()
   root.phase=2
  }else if(root.phase===2){
   if(panel.languageMode!=="en"||panel.themeMode!=="dark"){root.fail("appearance signal routing");return}
   root.find(panel,"settingsTab_thermal").clicked();root.phase=3
  }else if(root.phase===3){
   if(!controls.visible||!controls.ready||appearance.visible||updates.visible){root.fail("thermal group visibility");return}
   picker.activated(5);apply.clicked()
   if(root.received!==1||root.target!==75){root.fail("picker signal");return}
   panel.snapshot=root.sample(false);root.phase=4
  }else if(root.phase===4){
   if(controls.ready||apply.enabled){root.fail("old helper must not accept a save");return}
   root.find(panel,"settingsTab_updates").clicked();root.phase=5
  }else if(root.phase===5){
   if(!updates.visible||controls.visible||appearance.visible){root.fail("updates group visibility");return}
   root.find(panel,"checkUpdates").clicked();root.find(panel,"automaticUpdates").clicked();root.find(panel,"installUpdate").clicked()
   if(root.checks!==1||root.updates!==1||root.toggles!==1||panel.automaticUpdates){root.fail("update signal routing");return}
   root.find(panel,"settingsTab_bar").clicked();root.phase=6
  }else if(root.phase===6){
   if(!root.find(panel,"barSettings").visible||updates.visible){root.fail("bar group visibility");return}
   root.find(panel,"settingsTab_history").clicked();root.phase=7
  }else if(root.phase===7){
   if(!root.find(panel,"historySettings").visible||root.find(panel,"barSettings").visible){root.fail("history group visibility");return}
   root.find(panel,"settingsTab_alerts").clicked();root.phase=8
  }else if(root.phase===8){
   if(!root.find(panel,"alertsSettings").visible||root.find(panel,"historySettings").visible){root.fail("alerts group visibility");return}
   nav.clicked();root.phase=9
  }else if(root.phase===9){
   if(panel.settingsOpen||!metrics.visible||settings.visible){root.fail("return to overview");return}
   var sample=root.sample(true);sample.platform.capabilities={btop:false,notifications:false,smart:false,thermal:false,thermal_missing:["polkit","ryzenadj"],updates:false,setup:true}
   panel.snapshot=sample;panel.settingsOpen=true;settings.section="alerts";root.phase=10
  }else if(root.phase===10){
   if(root.find(panel,"alertsToggle").enabled||root.find(panel,"smartAlertsToggle").enabled){root.fail("missing notification dependencies");return}
   settings.section="history";root.phase=11
  }else if(root.phase===11){
   if(root.find(panel,"btopAction").enabled){root.fail("missing btop");return}
   settings.section="thermal";root.phase=12
  }else if(root.phase===12){
   if(controls.ready||apply.enabled||root.find(panel,"thermalStatus").text.indexOf("polkit")===-1){root.fail("missing thermal dependencies");return}
   settings.section="updates";root.phase=13
  }else if(root.phase===13){
   if(root.find(panel,"checkUpdates").enabled||root.find(panel,"automaticUpdates").enabled){root.fail("missing TLS support");return}
   settings.section="general";root.phase=14
  }else if(root.phase===14){
   var extras=root.find(panel,"manageExtras")
   if(!extras.enabled){root.fail("late extras setup inaccessible");return}
   extras.clicked();if(root.extras!==1){root.fail("extras signal routing");return}
   panel.snapshot=root.sample(true);settings.section="alerts";root.phase=15
  }else if(root.phase===15){
   if(!root.find(panel,"alertsToggle").enabled||!root.find(panel,"smartAlertsToggle").enabled){root.fail("new notification dependencies not detected");return}
   settings.section="history";root.phase=16
  }else if(root.phase===16){
   if(!root.find(panel,"btopAction").enabled){root.fail("new btop not detected");return}
   settings.section="thermal";root.phase=17
  }else if(root.phase===17){
   if(!controls.ready||!apply.enabled){root.fail("new thermal dependencies not detected");return}
   settings.section="updates";root.phase=18
  }else{
   if(!root.find(panel,"checkUpdates").enabled||!root.find(panel,"automaticUpdates").enabled){root.fail("new TLS support not detected");return}
   console.log("THERMAL_UI_OK six settings groups, signal routing, dependency guards and live availability recovery");Qt.quit()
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
  print('Native settings UI passed: six groups, navigation, extras action, dependency guards and live availability recovery; no privileged calls.')

if __name__=='__main__':main()

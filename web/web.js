'use strict';
// This file is only loaded by the browser edition.
document.body.classList.add('web-reader');
function webState(){return {apostolicFathers:true,lang:language,route:{...route,scroll:main.scrollTop,anchor:readingAnchor()},stack:stack.map(r=>({...r}))};}
let restoring=false;
const originalGo=go, originalBack=appBack, originalSwitch=switchLanguage;
go=function(r,options={}){
 if(!restoring)history.replaceState(webState(),'');
 originalGo(r,options);
 if(!restoring){const s=webState();if(options.replace)history.replaceState(s,'');else history.pushState(s,'');}
};
appBack=function(){if(focusMode||selection!==null)return originalBack();if(stack.length){history.back();return true;}if(route.view!=='library'){go({view:'library'},{root:true});return true;}return false;};
window.appBack=appBack;back.onclick=appBack;
switchLanguage=function(next){if(next===language)return;history.replaceState(webState(),'');originalSwitch(next);history.pushState(webState(),'');};
languageButton.onclick=()=>switchLanguage(english?'uk':'en');
history.replaceState(webState(),'');
window.addEventListener('popstate',event=>{
 const s=event.state;if(!s||!s.apostolicFathers)return;
 restoring=true;
 try{saveReading();persist();clearTimeout(scrollTimer);if(focusMode)toggleFocus(false);if(s.lang!==language)originalSwitch(s.lang);
 const candidate=s.route||{view:'library'};const valid=r=>r&&['library','group','reader','search','bookmarks','settings','about'].includes(r.view)&&(!['reader','group'].includes(r.view)||byId.has(r.id));
 route=valid(candidate)?candidate:{view:'library'};stack=Array.isArray(s.stack)?s.stack.filter(valid):[];selection=null;render();}
 finally{restoring=false;}
});
window.addEventListener('keydown',e=>{if(e.key==='Escape'&&(focusMode||selection!==null)){e.preventDefault();appBack();}});
if('serviceWorker' in navigator&&['https:','http:'].includes(location.protocol)){
 let reloading=false,controlled=!!navigator.serviceWorker.controller;
 const refresh=()=>{if(reloading)return;reloading=true;saveReading();persist();try{sessionStorage.setItem('fathers-reload-route',JSON.stringify(webState()))}catch(_){}location.reload();};
 navigator.serviceWorker.addEventListener('controllerchange',()=>{if(controlled)refresh();else controlled=true;});
 navigator.serviceWorker.addEventListener('message',e=>{if(e.data?.type==='FATHERS_UPDATED')refresh();});
 const check=()=>navigator.serviceWorker.getRegistration().then(r=>r?.update()).catch(()=>{});
 navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'}).then(check).catch(e=>console.warn('Offline cache unavailable',e));
 window.addEventListener('online',check);
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)check();});
 try{
  const saved=JSON.parse(sessionStorage.getItem('fathers-reload-route')||'null');
  sessionStorage.removeItem('fathers-reload-route');
  if(saved?.apostolicFathers&&saved.lang===language&&saved.route&&(!['reader','group'].includes(saved.route.view)||byId.has(saved.route.id))){
   route=saved.route;stack=Array.isArray(saved.stack)?saved.stack:[];render();history.replaceState(webState(),'');
  }
 }catch(_){} 
}

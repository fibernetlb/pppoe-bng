import {readFileSync} from 'node:fs';
import {stripTypeScriptTypes} from 'node:module';
import {Script,createContext} from 'node:vm';
import assert from 'node:assert/strict';
const base=new URL('./src/',import.meta.url);
const source=readFileSync(new URL('dashboard_modes.ts',base),'utf8');
const runtime=stripTypeScriptTypes(source,{mode:'strip'});
const html=readFileSync(new URL('web/index.html',base),'utf8');
const app=readFileSync(new URL('web/app.js',base),'utf8');
const css=readFileSync(new URL('web/style.css',base),'utf8');
new Script(app);
assert(!/\b(fetch|setInterval|setTimeout|XMLHttpRequest|WebSocket)\s*\(/.test(source));
for(const id of ['normal-navigation','mikrotik-navigation','dashboard-mode-button','dashboard-mode-menu'])assert.equal(html.split('id="'+id+'"').length-1,1);
for(const key of ['overview','ethernet','vlan_manager','pppoe','active_users','ip','client_firewall','routes','wireos','tuning','updates','access','admin_networks','domain','notes','qos','nas','radius_attributes','qos_groups','torch','asn_refresh'])assert(source.includes("key:'"+key+"'"),key);
assert(source.includes("group('More',rest)"));
assert(css.includes('@media(min-width:901px)'));
assert(css.includes('@media(max-width:900px)'));
assert(app.includes("selectedDashboardTab=name;window.dispatchEvent(new Event('dashboard-tab-change'));"));
const modeFunction=runtime.slice(runtime.indexOf('function setDashboardMode('),runtime.indexOf("dashboardModeButton.addEventListener('click'"));
for(const value of ['normal','mikrotik','invalid']){
 for(const storageFails of [false,true]){
  const label={textContent:''};const radios=['normal','mikrotik'].map(mode=>({dataset:{mode},setAttribute(k,v){this[k]=v}}));
  let saves=0,selection=0,closed=0;
  const context={dashboardMode:'normal',document:{body:{dataset:{}}},normalNavigation:{hidden:false},mikrotikNavigation:{hidden:true},dashboardModeButton:{querySelector:()=>label},dashboardModeMenu:{querySelectorAll:()=>radios},dashboardModeKey:'bng-dashboard-mode-v1',localStorage:{setItem(){saves++;if(storageFails)throw Error('blocked')}},updateMikrotikSelection(){selection++},sidebarOpen(v){context.pinned=v},dashboardSidebarPinned(){return context.dashboardMode==='mikrotik'},dashboardModeMenuClose(){closed++}};
  createContext(context);new Script(modeFunction).runInContext(context);
  context.setDashboardMode(value);
  const expected=value==='mikrotik'?'mikrotik':'normal';assert.equal(context.dashboardMode,expected);assert.equal(context.document.body.dataset.dashboardMode,expected);assert.equal(context.normalNavigation.hidden,expected==='mikrotik');assert.equal(context.mikrotikNavigation.hidden,expected!=='mikrotik');assert.equal(radios.filter(r=>r['aria-checked']==='true').length,1);assert.equal(saves,1);assert.equal(selection,1);assert.equal(closed,1);
  context.setDashboardMode(value,false);assert.equal(saves,1);
 }
}
console.log('Dashboard mode syntax, integration, route coverage, six storage/mode cases and no-polling checks passed.');

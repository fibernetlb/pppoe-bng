import {readFileSync} from 'node:fs';import {Script,createContext} from 'node:vm';import assert from 'node:assert/strict';import {stripTypeScriptTypes} from 'node:module';
const root=new URL('./src/',import.meta.url),read=n=>readFileSync(new URL(n,root),'utf8'),source=read('interface_workspace.ts'),app=read('web/app.js'),html=read('web/index.html');new Script(app);
for(const id of ['network_interfaces-tab','network_interfaces-panel','workspace-table-tab','workspace-lists-tab','workspace-ethernet-tab','workspace-vlan-tab','interface-table-head','interface-table-rows'])assert.equal(html.split('id="'+id+'"').length-1,1,id);
assert(!/\b(setInterval|setTimeout|fetch|WebSocket)\s*\(/.test(source));
assert(read('dashboard_modes.ts').includes("add(mikrotikNavigation,{key:'network_interfaces',label:'Interfaces'})"));
assert(!read('dashboard_modes.ts').includes("group('Interfaces'"));
for(const name of ['interface_lists','ethernet','vlan_manager'])assert(new RegExp('<button hidden[^>]*id="'+name+'-tab"').test(html));
assert(read('settings.ts').includes("button[role=tab]:not([hidden])"));assert(read('dashboard_visibility.ts').includes('pauseInterfaceTable();'));
const runtime=stripTypeScriptTypes(source,{mode:'strip'}),start=runtime.indexOf('async function pollInterfaceTable()'),end=runtime.indexOf('\n',start),poll=runtime.slice(start,end);
for(const [tab,view,live,elapsed,expected] of [['network_interfaces','table',true,2001,1],['overview','table',true,5000,0],['network_interfaces','lists',true,5000,0],['network_interfaces','table',false,5000,0],['network_interfaces','table',true,1000,0]]){
 let calls=0;const context={selectedDashboardTab:tab,workspaceTab:view,interfaceTableLive:{checked:live},interfaceTableAt:10000-elapsed,Date:{now:()=>10000},loadInterfaceTable:async()=>{calls++}};createContext(context);new Script(poll).runInContext(context);await context.pollInterfaceTable();assert.equal(calls,expected)
}
console.log('Unified sidebar, inner tabs, safe integration and five visible/live/timing polling guards passed.');

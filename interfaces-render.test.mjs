import {readFileSync} from 'node:fs';import {Script,createContext} from 'node:vm';import assert from 'node:assert/strict';
const app=readFileSync(new URL('./src/web/app.js',import.meta.url),'utf8');new Script(app);
const start=app.indexOf('async function summary()'),end=app.indexOf('\n',start),summary=app.slice(start,end);
const ns=app.indexOf('function networkViewVisible()'),ne=app.indexOf('\n',ns),network=app.slice(ns,ne);
for(const [pane,ethernetExpected,vlanExpected] of [['ethernet',1,0],['vlan',0,1],['table',0,0],['lists',0,0]]){
 let ethernet=0,vlan=0,parents=0,resources=0,reads=0;
 const context={selectedDashboardTab:'network_interfaces',workspaceTab:pane,byId:id=>({hidden:id==='ethernet-panel'?pane!=='ethernet':id==='vlan_manager-panel'?pane!=='vlan':true}),tuningResourcesVisible:()=>false,get:async path=>{assert.equal(path,'/api/summary?view=interfaces');reads++;return {at:new Date().toISOString(),nics:[{name:'eth0'}],vlan_metrics:{VLAN100:{name:'VLAN100'}},accel:{}}},renderHeaderMetrics(){},renderOverviewConnectedSessions(){},renderResources(){resources++},renderTuningUsage(){},renderEthernet(rows){assert.equal(rows[0].name,'eth0');ethernet++},updateVLANParents(){parents++},renderVLANMetrics(){vlan++},put(){},dashboardClockNow:()=>Date.now(),Date,badge(){},errors(){},dashboardIsPause:()=>false};createContext(context);new Script(network+'\n'+summary).runInContext(context);await context.summary();assert.equal(ethernet,ethernetExpected,pane);assert.equal(vlan,vlanExpected,pane);assert.equal(parents,ethernetExpected||vlanExpected,pane);assert.equal(resources,0);assert.equal(reads,1)
}
console.log('Real runtime summary: Ethernet/VLAN data renders; table/list and hidden resource guards preserved.');

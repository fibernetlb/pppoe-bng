const fs=require('fs'),vm=require('vm'),assert=require('assert');
const source=fs.readFileSync(process.argv[2]||__dirname+'/app.js','utf8');
function setup({edit=true,old='VLAN1020',next='VLAN1021',label='Human-readable service label',fail=false}={}){
 const callbacks={},els=new Map(),fields={id:{value:'1021'},name:{value:label},interface_name:{value:next},parent:{value:'enp7s0f0'}};
 for(const f of Object.values(fields))f.removeAttribute=()=>{};
 const calls=[],ctx={vlanBusy:false,vlanPlan:{edit,name:next,message:'review'},vlanEditingOld:old,byId:id=>{if(!els.has(id))els.set(id,{disabled:false,addEventListener:(kind,fn)=>callbacks[id+':'+kind]=fn});return els.get(id)},vlanField:key=>fields[key],vlanDialog:{close(){},showModal(){}},put(){},loadVLANs:async()=>{},configRequest:async(path,body)=>{calls.push({path,body});if(fail)throw Error('server declined');return path.endsWith('/preview')?{name:body.name,message:'review'}:{message:'saved'}},dashboardIsPause:()=>false,vlanError:e=>{throw e},vlanForm:{addEventListener:(kind,fn)=>callbacks['form:'+kind]=fn}};
 vm.createContext(ctx);
 for(const needle of ["vlanForm.addEventListener('submit'","byId('vlan-confirm').addEventListener('click'"]){const line=source.split('\n').find(l=>l.startsWith(needle));assert(line,'Missing actual application handler');vm.runInContext(line,ctx)}
 return {ctx,fields,calls,apply:()=>callbacks['vlan-confirm:click'](),review:()=>callbacks['form:submit']({preventDefault(){}})};
}
(async()=>{
 let t=setup();await t.apply();assert.equal(t.ctx.vlanEditingOld,'VLAN1021','Rename must retain system interface name, not its label');
 t.fields.id.value='1021';await t.review();assert.equal(t.calls.at(-1).body.old_name,'VLAN1021');assert.equal(t.calls.at(-1).body.id,1021);
 t.ctx.vlanPlan.name='VLAN1022';await t.apply();await t.review();assert.equal(t.calls.at(-1).body.old_name,'VLAN1022','Repeated edits must use the last applied interface name');
 t=setup({old:'VLAN1021',next:'VLAN1021',label:'Another service name'});await t.apply();assert.equal(t.ctx.vlanEditingOld,'VLAN1021','Label edits must not become ownership identifiers');
 t=setup();t.fields.interface_name.value='UNREVIEWED';await t.apply();assert.equal(t.ctx.vlanEditingOld,'VLAN1021','Identity must come from the applied review, not mutable form text');
 t=setup({fail:true});await t.apply();assert.equal(t.ctx.vlanEditingOld,'VLAN1020','A failed apply must retain the previous identity');
 t=setup({edit:false,old:''});await t.apply();assert.equal(t.ctx.vlanEditingOld,'','Adding a VLAN must not falsely become an edit');
 console.log(JSON.stringify({passed:true,checks:7,actual_application_handlers:true,repeated_edits_verified:true}));
})().catch(e=>{console.error(e.message);process.exitCode=1});

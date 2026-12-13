package main

import (
 "context"
 "crypto/sha256"
 "os"
 "path/filepath"
 "strings"
 "testing"
)

// Explicit opt-in read-only fixture. Never calls a save, apply or service action.
func TestPoolRegistryIdleCloneReadOnly(t *testing.T){
 state:=os.Getenv("ISP_POOL_IDLE_CLONE_STATE");if state==""{t.Skip("explicit clone inventory fixture only")}
 if state!="/var/lib/isp-dashboard-config"{t.Fatal("unexpected clone state path")}
 paths:=[]string{filepath.Join(state,"pppoe.json"),filepath.Join(state,"ip-pools.json"),filepath.Join(state,radiusPoolRegistryName),"/opt/isp-dashboard/isp-dashboard"}
 configs,_:=filepath.Glob("/etc/accel-ppp/servers/*/accel-ppp.conf");paths=append(paths,configs...);before:=map[string][32]byte{}
 for _,p:=range paths{b,e:=os.ReadFile(p);if e!=nil{t.Fatal("cannot fingerprint fixture input",p,e)};before[p]=sha256.Sum256(b)}
 ppp,err:=loadPPPState(state);if err!=nil{t.Fatal(err)};pools,err:=loadIPPools(state);if err!=nil{t.Fatal(err)}
 engine:=newApplyEngine(state);engine.run=func(ctx context.Context,n string,args []string,in string)(string,error){
  readOnly:=in==""&&((n=="systemctl"&&len(args)>0&&args[0]=="show")||(n=="ip"&&len(args)>0&&args[0]=="-j")||(n=="accel-cmd"&&len(args)>0&&strings.HasPrefix(args[len(args)-1],"show sessions ")))
  if !readOnly{t.Fatal("unexpected command in read-only fixture",n,args)};return fixedCommand(ctx,n,args,in)
 }
 a:=&configAgent{state:state,engine:engine,ppp:ppp,ipPools:pools};candidate,err:=a.poolRegistryCandidate();if err!=nil{t.Fatal(err)}
 if !strings.HasPrefix(candidate,"dashboard-radius-pools-v1\n"){t.Fatal("invalid candidate")}
 skipped:=0;for _,s:=range ppp.Servers{if a.poolRegistryServerIdle(s){skipped++}}
 for _,p:=range paths{b,e:=os.ReadFile(p);if e!=nil||sha256.Sum256(b)!=before[p]{t.Fatal("fixture changed production file",p,e)}}
 t.Logf("read-only candidate ready; %d servers, %d positively stopped/boot-disabled profiles",len(ppp.Servers),skipped)
}

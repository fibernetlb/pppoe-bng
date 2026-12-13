package main

import (
 "context"
 "encoding/json"
 "errors"
 "fmt"
 "os"
 "path/filepath"
 "strings"
 "testing"
)

func idleRegistryFixture(t *testing.T, disabled bool, runtime *string, lookupError *bool)*configAgent{
 t.Helper();e:=fakeApplyEngine(t,false);original:=e.run
 e.run=func(ctx context.Context,n string,args []string,in string)(string,error){
  if n=="ip"{return `[{"ifindex":1,"ifname":"lo","mtu":65536,"flags":["UP"],"addr_info":[]}]`,nil}
  if n=="systemctl"&&len(args)>2&&args[0]=="show" {
   if args[1]==pppUnitName(1){if *lookupError{return "",errors.New("fixture status unavailable")};return *runtime,nil}
   if args[1]=="--no-pager"{return "Id="+pppUnitName(1)+"\nActiveState=inactive\nMainPID=0\n",nil}
  }
  return original(ctx,n,args,in)
 }
 s:=radiusTestServer();s.Options.RadiusPools=true;s.Disabled=disabled;s.Applied=1
 a:=&configAgent{state:e.state,engine:e,ppp:PPPState{Revision:1,Pools:&PPPSharedPools{1,2},Servers:[]PPPServer{s}},ipPools:IPPoolState{Revision:1,Pools:[]IPPool{{ID:1,Name:"local",Range:"10.101.0.0/16"},{ID:2,Name:"remote",Range:"100.101.200.0/21"}}}}
 old:="dashboard-radius-pools-v1\nremote\t100.100.200.1\t100.100.207.254\n";if err:=atomicFile(filepath.Join(a.state,radiusPoolRegistryName),[]byte(old),0600);err!=nil{t.Fatal(err)}
 cfg:=fmt.Sprintf("[dashboard-pool]\nlocal-start=10.100.0.1\nlocal-end=10.100.255.254\npool-file=%s\nfallback-pool=remote\n",filepath.Join(a.state,radiusPoolRegistryName))
 if err:=e.write("/etc/accel-ppp/servers/1/accel-ppp.conf",[]byte(cfg),0600);err!=nil{t.Fatal(err)}
 return a
}
const idleRegistryState="LoadState=loaded\nActiveState=inactive\nUnitFileState=disabled\nMainPID=0\n"
func TestPoolRegistryIdleEligibility(t *testing.T){
 cases:=[]struct{name,state string;disabled,lookupError,allow bool}{
  {"verified idle",idleRegistryState,true,false,true},
  {"dashboard enabled",idleRegistryState,false,false,false},
  {"running",strings.ReplaceAll(idleRegistryState,"inactive","active"),true,false,false},
  {"activating",strings.ReplaceAll(idleRegistryState,"inactive","activating"),true,false,false},
  {"boot enabled",strings.ReplaceAll(idleRegistryState,"UnitFileState=disabled","UnitFileState=enabled"),true,false,false},
  {"unknown load",strings.ReplaceAll(idleRegistryState,"LoadState=loaded","LoadState=not-found"),true,false,false},
  {"live pid",strings.ReplaceAll(idleRegistryState,"MainPID=0","MainPID=123"),true,false,false},
  {"status failed",idleRegistryState,true,true,false},
  {"incomplete", "ActiveState=inactive\n",true,false,false},
  {"duplicate",idleRegistryState+"MainPID=0\n",true,false,false},
 }
 for _,tc:=range cases{t.Run(tc.name,func(t *testing.T){state,bad:=tc.state,tc.lookupError;a:=idleRegistryFixture(t,tc.disabled,&state,&bad);text,err:=a.poolRegistryCandidate();if tc.allow{if err!=nil||!strings.Contains(text,"100.101.200.1"){t.Fatal(text,err)}}else if err==nil||!strings.Contains(err.Error(),"Server 1 (server0): local gateway pool changes"){t.Fatal("unsafe skip or unclear blocker",err)}})}
}
func TestPoolRegistryIdleRuntimeChangeBlocksApply(t *testing.T){
 state,bad:=idleRegistryState,false;a:=idleRegistryFixture(t,true,&state,&bad);path:=filepath.Join(a.state,radiusPoolRegistryName);before,_:=os.ReadFile(path)
 w:=sharedPost(a,"/api/ip/pools/live/preview",map[string]any{});if w.Code!=200{t.Fatal(w.Code,w.Body.String())};var plan struct{Token string `json:"token"`};json.Unmarshal(w.Body.Bytes(),&plan)
 state=strings.ReplaceAll(state,"UnitFileState=disabled","UnitFileState=enabled")
 w=sharedPost(a,"/api/ip/pools/live/apply",map[string]any{"token":plan.Token,"confirm":true});if w.Code!=409{t.Fatal("runtime change ignored",w.Code,w.Body.String())};after,_:=os.ReadFile(path);if string(after)!=string(before){t.Fatal("registry changed after unsafe review")}
}
func TestPoolRegistryIdleApplyPreservesServerFiles(t *testing.T){
 state,bad:=idleRegistryState,false;a:=idleRegistryFixture(t,true,&state,&bad);path:=a.engine.path("/etc/accel-ppp/servers/1/accel-ppp.conf");before,_:=os.ReadFile(path);revision:=a.ppp.Revision
 w:=sharedPost(a,"/api/ip/pools/live/preview",map[string]any{});if w.Code!=200{t.Fatal(w.Code,w.Body.String())};var plan struct{Token string `json:"token"`};json.Unmarshal(w.Body.Bytes(),&plan)
 w=sharedPost(a,"/api/ip/pools/live/apply",map[string]any{"token":plan.Token,"confirm":true});if w.Code!=200{t.Fatal(w.Code,w.Body.String())};after,_:=os.ReadFile(path)
 if string(before)!=string(after)||a.ppp.Revision!=revision||!a.ppp.Servers[0].Disabled{t.Fatal("idle profile changed by remote publication")}
}

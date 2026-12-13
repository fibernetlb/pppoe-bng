package main

import (
 "context"
 "errors"
 "os"
 "strings"
 "testing"
)

// Exercise the generated service from a complete successful activation. A clone
// must find module dependencies in the installed tree, without old build paths.
func TestPPPLoaderUnitUsesInstalledLibraries(t *testing.T) {
 e:=fakeApplyEngine(t,false);original:=e.run
 e.run=func(ctx context.Context,n string,args []string,in string)(string,error){
  if n=="accel-cmd" {if args[len(args)-1]=="show stat" {return "uptime: 1",nil};return "server0 0 active",nil}
  return original(ctx,n,args,in)
 }
 a:=&configAgent{state:t.TempDir(),engine:e,ppp:PPPState{Servers:[]PPPServer{testPPPServer()}}}
 if err:=a.applyPPP(PPPReview{Server:testPPPServer(),Config:"fixture",Snapshot:exampleSnapshot()});err!=nil {t.Fatal(err)}
 unit,err:=os.ReadFile(e.path("/etc/systemd/system/"+pppUnitName(1)));if err!=nil {t.Fatal(err)}
 text:=string(unit)
 if strings.Count(text,"Environment=LD_LIBRARY_PATH=/opt/accel-ppp/1.15.0/lib64/accel-ppp\n")!=1||strings.Contains(text,"/opt/isp-stage/") {t.Fatal("missing installed dependency path",text)}
 if !strings.Contains(text,"ExecStart=/opt/accel-ppp/1.15.0/sbin/accel-pppd -c /etc/accel-ppp/servers/1/accel-ppp.conf\n") {t.Fatal("daemon command changed",text)}
}

func TestPPPLoaderFailureRestoresPreviousUnit(t *testing.T) {
 e:=fakeApplyEngine(t,false);original:=e.run
 e.run=func(ctx context.Context,n string,args []string,in string)(string,error){
  if n=="systemctl"&&args[0]=="restart" {return "",errors.New("fixture startup failure")}
  return original(ctx,n,args,in)
 }
 path:="/etc/systemd/system/"+pppUnitName(1);old:=[]byte("[Service]\nExecStart=/previous-daemon\n")
 if err:=e.write(path,old,0600);err!=nil {t.Fatal(err)}
 a:=&configAgent{state:t.TempDir(),engine:e,ppp:PPPState{Servers:[]PPPServer{testPPPServer()}}}
 if err:=a.applyPPP(PPPReview{Server:testPPPServer(),Config:"fixture",Snapshot:exampleSnapshot()});err==nil {t.Fatal("expected activation failure")}
 got,err:=os.ReadFile(e.path(path));if err!=nil||string(got)!=string(old) {t.Fatal("previous unit not restored",err)}
 if a.ppp.Servers[0].Applied!=0 {t.Fatal("failed activation marked applied")}
}

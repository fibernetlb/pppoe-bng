package main

import (
 "context"
 "errors"
 "net"
 "net/netip"
 "os"
 "sort"
 "strings"
 "testing"
)

func managementFixture(t *testing.T)(*configAgent,PPPServer,[]string){
 t.Helper();name:=os.Getenv("ISP_MANAGEMENT_REVIEW_INTERFACE");if name==""{t.Skip("explicit read-only clone fixture only")}
 iface,err:=net.InterfaceByName(name);if err!=nil{t.Fatal(err)};addresses,err:=iface.Addrs();if err!=nil{t.Fatal(err)}
 ips:=[]string{};hasIPv4:=false;for _,a:=range addresses{ips=append(ips,a.String());p,e:=netip.ParsePrefix(a.String());if e==nil&&p.Addr().Is4()&&p.Addr().IsGlobalUnicast(){hasIPv4=true}}
 if !hasIPv4{t.Fatal("fixture must have a real IPv4 address")};sort.Strings(ips)
 e:=fakeApplyEngine(t,false);original:=e.run;e.run=func(ctx context.Context,n string,args []string,in string)(string,error){if n=="ip"{if len(args)>0&&args[0]=="-j"{return fixedCommand(ctx,n,args,in)};t.Fatal("unexpected network mutation in read-only fixture",args)};return original(ctx,n,args,in)}
 s:=testPPPServer();s.Interface=name
 a:=&configAgent{state:t.TempDir(),engine:e,ppp:PPPState{Servers:[]PPPServer{s},Users:[]PPPUser{{Username:"fixture-user",Enabled:true}}}}
 return a,s,ips
}
func TestPPPManagementReviewCloneFixture(t *testing.T){
 a,s,addresses:=managementFixture(t);before,err:=liveSnapshot(s.Interface);if err!=nil{t.Fatal(err)}
 review,err:=a.reviewPPP(s.ID,"management-fixture");if err!=nil{t.Fatal(err)}
 if !strings.Contains(strings.Join(review.Changes,"\n"),"Existing IP services, management addresses and routes stay in place") {t.Fatal("coexistence scope missing")}
 if !strings.Contains(review.Config,"interface="+s.Interface){t.Fatal("wrong PPPoE interface")}
 after,err:=liveSnapshot(s.Interface);if err!=nil||!before.equalIdentity(after)||before.MTU!=after.MTU{t.Fatal("management identity changed",err)}
 iface,_:=net.InterfaceByName(s.Interface);got,_:=iface.Addrs();values:=[]string{};for _,v:=range got{values=append(values,v.String())};sort.Strings(values)
 if strings.Join(values,",")!=strings.Join(addresses,","){t.Fatal("interface addresses changed")}
}
func TestPPPManagementOverlapCloneFixture(t *testing.T){
 a,s,addresses:=managementFixture(t)
 for _,v:=range addresses{p,_:=netip.ParsePrefix(v);if p.Addr().Is4(){ip:=p.Addr();s.LocalPool=ip.Prev().String()+"-"+ip.Next().String();break}}
 a.ppp.Servers=[]PPPServer{s};_,err:=a.reviewPPP(s.ID,"management-fixture")
 if err==nil||!strings.Contains(err.Error(),"Pool overlaps an address assigned"){t.Fatal("management pool-overlap protection lost",err)}
}
func TestPPPManagementApplyKeepsNetwork(t *testing.T){
 for _,fail:=range []bool{false,true}{t.Run(map[bool]string{false:"success",true:"rollback"}[fail],func(t *testing.T){
  e:=fakeApplyEngine(t,false);original:=e.run
  e.run=func(ctx context.Context,n string,args []string,in string)(string,error){
   if n=="ip"&&strings.Join(args," ")!="link set dev server0 up"{t.Fatal("unexpected management network change",args)}
   if n=="systemctl"&&args[0]=="restart"&&fail{return "",errors.New("fixture startup failure")}
   if n=="accel-cmd"{if args[len(args)-1]=="show stat"{return "uptime: 1",nil};return "server0 0 active",nil}
   return original(ctx,n,args,in)
  }
  s:=testPPPServer();snap:=exampleSnapshot();snap.Interface="server0";snap.ParentInterface="server0";snap.Up=true;snap.ParentUp=true;snap.Uplink="server0";snap.ManagementIP="192.0.2.1";snap.HostIPs=[]string{"192.0.2.1"}
  a:=&configAgent{state:t.TempDir(),engine:e,ppp:PPPState{Servers:[]PPPServer{s}}};err:=a.applyPPP(PPPReview{Server:s,Config:"fixture",Snapshot:snap})
  if (err!=nil)!=fail{t.Fatal("unexpected activation result",err)}
 })}
}

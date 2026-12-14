"""Packet-level discovery test, private network namespace and synthetic services only."""
import hashlib,json,os,socket,struct,subprocess,sys,tempfile,time
from pathlib import Path
S=Path(__file__).resolve().parent
LIB='/opt/accel-ppp/1.15.0/lib64/accel-ppp'
def run(args,**kw):
 r=subprocess.run(args,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,**kw)
 if r.returncode:raise AssertionError(r.stdout)
 return r
if '--child' in sys.argv:
 assert os.readlink('/proc/self/ns/net')!=os.readlink('/proc/1/ns/net')
 root=Path(sys.argv[-1]);generated=(S/'generated-service.conf').read_text();block=generated.split('[pppoe]\n',1)[1].split('\n[chap-secrets]',1)[0].replace('interface=server0','interface=fixture0')
 for args in [['ip','link','set','lo','up'],['ip','link','add','fixture0','type','veth','peer','name','fixture1'],['ip','link','set','fixture0','up'],['ip','link','set','fixture1','up'],['ip','addr','add','192.0.2.1/24','dev','fixture0']]:run(args)
 cfg=root/'accel.conf';cfg.write_text(f'[modules]\nlog_file\n/opt/isp-dashboard/accel-modules/libpppd_compat.so\n/opt/isp-dashboard/accel-modules/libpppoe.so\nauth_pap\n[core]\nthread-count=1\nlog-error={root}/core.log\n[pppoe]\n'+block+f'\n[cli]\ntcp=127.0.0.1:2999\n[log]\nlog-file={root}/accel.log\nlevel=3\n')
 env=dict(os.environ,LD_LIBRARY_PATH=LIB);results=[]
 with (root/'stdout.log').open('w') as output:
  proc=subprocess.Popen(['/opt/accel-ppp/1.15.0/sbin/accel-pppd','-c',str(cfg)],env=env,stdout=output,stderr=subprocess.STDOUT)
  try:
   for _ in range(60):
    result=subprocess.run(['/opt/accel-ppp/1.15.0/bin/accel-cmd','-H','127.0.0.1','-p','2999','show stat'],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=2,env=env)
    if result.returncode==0 and 'uptime' in result.stdout:break
    assert proc.poll() is None,(root/'core.log').read_text();time.sleep(.1)
   else:raise AssertionError('isolated daemon not ready: '+result.stdout+' '+(root/'core.log').read_text()+' '+(root/'accel.log').read_text())
   sock=socket.socket(socket.AF_PACKET,socket.SOCK_RAW,socket.htons(0x8863));sock.bind(('fixture1',0));sock.settimeout(.1);base=sock.getsockname()[4]
   def tag(k,v):return struct.pack('!HH',k,len(v))+v
   def send(code,payload,mac,dst=b'\xff'*6):sock.send(dst+mac+struct.pack('!HBBHH',0x8863,0x11,code,0,len(payload))+payload)
   def recv(mac,code,wait=.6):
    end=time.monotonic()+wait
    while time.monotonic()<end:
     try:p=sock.recv(9000)
     except socket.timeout:continue
     if len(p)>=20 and p[:6]==mac and p[15]==code:return p
    return None
   for i,(service,accepted) in enumerate([(b'',True),(b'fiber',True),(b'home',True),(b'wrong',False),(b'Fiber',False)]):
    mac=base[:5]+bytes([(base[5]+i+1)%256]);host=b'service-fixture-'+bytes([i]);send(9,tag(0x101,service)+tag(0x103,host),mac);offer=recv(mac,7);assert bool(offer)==accepted,('PADI',service,accepted)
    if accepted:
     # Use exactly one Service-Name tag in PADR, even when PADO advertises multiple names.
     payload=tag(0x101,service)+tag(0x103,host);raw=offer[20:];pos=0
     while pos+4<=len(raw):
      kind,n=struct.unpack('!HH',raw[pos:pos+4]);value=raw[pos+4:pos+4+n];pos+=4+n
      if kind in (0x104,0x110):payload+=tag(kind,value)
     send(0x19,payload,mac,offer[6:12]);pads=recv(mac,0x65);assert pads and struct.unpack('!H',pads[16:18])[0]>0,('PADR/PADS',service,pads)
     sid=struct.unpack('!H',pads[16:18])[0];sock.send(pads[6:12]+mac+struct.pack('!HBBHH',0x8863,0x11,0xa7,sid,0))
    results.append({'service':service.decode(),'accepted':accepted,'padi_checked':True,'padr_checked':accepted})
   # A valid cookie obtained for a listed name must not permit an unlisted PADR.
   mac=base[:5]+bytes([(base[5]+20)%256]);host=b'negative-padr';send(9,tag(0x101,b'fiber')+tag(0x103,host),mac);offer=recv(mac,7);assert offer
   payload=tag(0x101,b'wrong')+tag(0x103,host);raw=offer[20:];pos=0
   while pos+4<=len(raw):
    kind,n=struct.unpack('!HH',raw[pos:pos+4]);value=raw[pos+4:pos+4+n];pos+=4+n
    if kind in (0x104,0x110):payload+=tag(kind,value)
   send(0x19,payload,mac,offer[6:12]);pads=recv(mac,0x65);assert not pads or struct.unpack('!H',pads[16:18])[0]==0,'unlisted PADR created session'
   results.append({'unlisted_padr_with_valid_cookie_rejected':True});sock.close()
  finally:
   proc.terminate()
   try:proc.wait(timeout=5)
   except subprocess.TimeoutExpired:proc.kill();proc.wait()
 print(json.dumps({'packet_checks':results,'isolated':True,'installed_module_unchanged':True}));sys.exit(0)
protected=[Path('/opt/isp-dashboard/isp-dashboard'),Path('/opt/isp-dashboard/accel-modules/libpppoe.so')]+list(Path('/etc/accel-ppp/servers').glob('*/accel-ppp.conf'))
before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
run([str(S/'dashboard-tests'),'-test.run','^TestPPPServiceNamesNativeFixture$'],env=dict(os.environ,ISP_SERVICE_FIXTURE_DIR=str(S)))
with tempfile.TemporaryDirectory(prefix='bng-service-names-',dir=S) as tmp:
 r=run(['unshare','--net',sys.executable,str(Path(__file__).resolve()),'--child',tmp],timeout=30);result=json.loads(r.stdout)
assert before=={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
result['production_files_unchanged']=True;(S/'reports/native-service-names.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))

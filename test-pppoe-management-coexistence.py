import hashlib,json,os,shutil,subprocess,sys,tempfile,time,http.client,http.server,socket,struct,threading
from pathlib import Path
LIB='/opt/accel-ppp/1.15.0/lib64/accel-ppp'
def run(args,**kw):return subprocess.run(args,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,**kw)
if '--child' in sys.argv:
 root=Path(sys.argv[-1]);fixed='--fixed' in sys.argv
 for args in [['ip','link','set','lo','up'],['ip','link','add','fixture0','type','veth','peer','name','fixture1'],['ip','link','set','fixture0','up'],['ip','link','set','fixture1','up'],['ip','addr','add','192.0.2.1/24','dev','fixture0']]:
  result=run(args);assert result.returncode==0,result.stdout

 assert run(['ip','route','add','default','via','192.0.2.2','dev','fixture0']).returncode==0
 address_before=run(['ip','-j','addr','show','dev','fixture0']).stdout
 routes_before=run(['ip','-j','route','show']).stdout
 class Handler(http.server.BaseHTTPRequestHandler):
  def do_GET(self):
   self.send_response(200);self.end_headers();self.wfile.write(b'management-ready')
  def log_message(self,*args):pass
 server=http.server.HTTPServer(('192.0.2.1',0),Handler)
 threading.Thread(target=server.serve_forever,daemon=True).start()
 def management_read():
  client=http.client.HTTPConnection('192.0.2.1',server.server_port,timeout=2)
  try:client.request('GET','/');response=client.getresponse();assert response.status==200 and response.read()==b'management-ready'
  finally:client.close()
 management_read()
 config=root/'accel.conf'
 config.write_text(f'''[modules]
log_file
/opt/isp-dashboard/accel-modules/libpppd_compat.so
/opt/isp-dashboard/accel-modules/libpppoe.so
auth_pap
[core]
log-error={root}/core.log
thread-count=1
[pppoe]
interface=fixture0
ac-name=isolated-loader-check
accept-any-service=1
[cli]
tcp=127.0.0.1:2999
[log]
log-file={root}/accel.log
level=3
''')
 env=dict(os.environ);env.pop('LD_LIBRARY_PATH',None)
 if fixed:env['LD_LIBRARY_PATH']=LIB
 with (root/'stdout.log').open('w') as log:
  proc=subprocess.Popen(['/opt/accel-ppp/1.15.0/sbin/accel-pppd','-c',str(config)],env=env,stdout=log,stderr=subprocess.STDOUT)
  try:
   result={'fixed_environment':fixed,'ready':False}
   for i in range(50):
    if proc.poll() is not None:break
    cmd=run([shutil.which('accel-cmd') or '/opt/accel-ppp/1.15.0/bin/accel-cmd','-H','127.0.0.1','-p','2999','show stat'],timeout=2)
    result['cli_status']=cmd.returncode;result['cli_output']=cmd.stdout
    if cmd.returncode==0 and 'uptime' in cmd.stdout:
     interfaces=run([shutil.which('accel-cmd') or '/opt/accel-ppp/1.15.0/bin/accel-cmd','-H','127.0.0.1','-p','2999','pppoe interface show'],timeout=2)
     result['interfaces']=interfaces.stdout
     if interfaces.returncode==0 and 'fixture0' in interfaces.stdout and 'active' in interfaces.stdout:
      result['ready']=True;result['interface']='fixture0';break
    time.sleep(.1)

   if fixed and result['ready']:
    management_read()
    wire=socket.socket(socket.AF_PACKET,socket.SOCK_RAW,socket.htons(0x8863));wire.bind(('fixture1',0));wire.settimeout(2)
    mac=wire.getsockname()[4]
    tags=struct.pack('!HH',0x0101,0)
    packet=b'\xff'*6+mac+struct.pack('!HBBHH',0x8863,0x11,0x09,0,len(tags))+tags
    try:
     wire.send(packet);pado=False
     for _ in range(10):
      frame=wire.recv(4096)
      if len(frame)>=20 and frame[12:14]==b'\x88\x63' and frame[15]==0x07 and frame[:6]==mac:pado=True;break
     assert pado,'No isolated PADO response'
    finally:wire.close()
    for _ in range(3):management_read()
    assert run(['ip','-j','addr','show','dev','fixture0']).stdout==address_before,'Interface addresses changed'
    assert run(['ip','-j','route','show']).stdout==routes_before,'Routes changed'
    result.update(management_http_healthy=True,padi_pado_passed=True,addresses_and_routes_unchanged=True)
   result['exit_status']=proc.poll();result['core_log']=(root/'core.log').read_text() if (root/'core.log').exists() else '';result['log']=(root/'accel.log').read_text() if (root/'accel.log').exists() else ''
  finally:
   if proc.poll() is None:
    proc.terminate()
    try:proc.wait(timeout=5)
    except subprocess.TimeoutExpired:proc.kill();proc.wait()
 server.shutdown();server.server_close();print(json.dumps(result));sys.exit(0)
protected=[Path('/opt/isp-dashboard/isp-dashboard')]+list(Path('/etc/accel-ppp/servers').glob('*/accel-ppp.conf'))
before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
modules=sorted(Path('/opt/isp-dashboard/accel-modules').glob('*.so'));missing={};fixed_missing={}
for p in modules:
 missing[p.name]=[s.strip() for s in run(['ldd',str(p)]).stdout.splitlines() if 'not found' in s]
 fixed_missing[p.name]=[s.strip() for s in run(['ldd',str(p)],env=dict(os.environ,LD_LIBRARY_PATH=LIB)).stdout.splitlines() if 'not found' in s]
assert not any(fixed_missing.values()),fixed_missing
results=[]
with tempfile.TemporaryDirectory(prefix='bng-loader-check-') as td:
 for fixed in [False,True]:
  root=Path(td)/str(fixed);root.mkdir()
  args=['unshare','--net',sys.executable,str(Path(__file__).resolve()),'--child']+(['--fixed'] if fixed else [])+[str(root)]
  p=run(args,timeout=20);assert p.returncode==0,p.stdout;results.append(json.loads(p.stdout))
assert not results[0]['ready'] and 'libsigchld.so' in results[0]['core_log'],results
assert results[1]['ready'],results
assert before=={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
report={'baseline_missing':missing,'fixed_missing':fixed_missing,'isolated_native_results':results,'production_files_unchanged':True,'production_pppoe_started':False}
print(json.dumps(report,indent=2))

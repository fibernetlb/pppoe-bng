#!/usr/bin/python3
"""Signed GitHub software updates. Configuration and session data are never payload targets."""
import argparse,hashlib,json,os,re,shutil,stat,subprocess,sys,tarfile,tempfile,time,urllib.request
from pathlib import Path
CONFIG=Path('/etc/bng-release/github.json');STATE=Path('/var/lib/bng-release');PUBLIC=Path('/etc/bng-release/release-public.pem')
ALLOWED={'usr/local/sbin/bng-update':None,'usr/local/lib/bng-release/dashboard-worker.py':None,'opt/isp-dashboard/isp-dashboard':'isp-dashboard.service','opt/accel-ppp/1.15.0/sbin/accel-pppd':'PPPOE','opt/accel-ppp/1.15.0/bin/accel-cmd':None}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def request(url,binary=False):
 assert url.startswith('https://api.github.com/'),'Only the GitHub API is accepted'
 token=os.environ.get('GITHUB_TOKEN')
 token_file=Path('/etc/bng-release/github-token')
 if not token and token_file.exists():
  assert not token_file.is_symlink() and token_file.stat().st_uid==0 and token_file.stat().st_mode&0o077==0,'GitHub token file must be root-only'
  token=token_file.read_text().strip()
 headers={'User-Agent':'BNG-release-client','Accept':'application/octet-stream' if binary else 'application/vnd.github+json'}
 if token:headers['Authorization']='Bearer '+token
 # Redirects to GitHub release storage must not receive the API authorization header.
 class Redirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,req,fp,code,msg,hdrs,newurl):
   result=super().redirect_request(req,fp,code,msg,hdrs,newurl)
   if result and not newurl.startswith('https://api.github.com/'):
    result.remove_header('Authorization')
   return result
 with urllib.request.build_opener(Redirect()).open(urllib.request.Request(url,headers=headers),timeout=30) as response:
  data=response.read(64*1024*1024+1)
 assert len(data)<=64*1024*1024,'Update asset is too large'
 return data if binary else json.loads(data)
def manifest(release,directory):
 assets={a['name']:a for a in release['assets']}
 for name in ['bng-manifest.json','bng-manifest.sig','bng-software.tar.gz']:
  assert name in assets,'Release lacks '+name
 for name in ['bng-manifest.json','bng-manifest.sig']:
  (directory/name).write_bytes(request(assets[name]['url'],True))
 subprocess.run(['openssl','pkeyutl','-verify','-pubin','-inkey',str(PUBLIC),'-rawin','-in',str(directory/'bng-manifest.json'),'-sigfile',str(directory/'bng-manifest.sig')],check=True,stdout=subprocess.DEVNULL)
 data=json.loads((directory/'bng-manifest.json').read_text())
 assert data['tag']==release['tag_name'] and data['architecture']=='x86_64'
 assert data['kernel']==os.uname().release,'Kernel ABI differs; use a separately qualified release'
 assert re.fullmatch(r'[A-Za-z0-9._-]{1,80}',data['tag'])
 assert data['files'] and len(data['files'])<=len(ALLOWED)
 assert all(f['path'] in ALLOWED and f['mode'] in [0o755,0o644] for f in data['files'])
 assert len({f['path'] for f in data['files']})==len(data['files'])
 return data,assets
def main():
 p=argparse.ArgumentParser();p.add_argument('action',choices=['check','apply','rollback']);p.add_argument('--tag');p.add_argument('--allow-session-reconnects',action='store_true');a=p.parse_args()
 assert os.geteuid()==0,'Run as root';os.umask(0o077);STATE.mkdir(parents=True,exist_ok=True)
 import fcntl
 with (STATE/'update.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  if a.action=='rollback':
   assert a.tag and re.fullmatch(r'[A-Za-z0-9._-]{1,80}',a.tag)
   backup=STATE/'backups'/a.tag;receipt=json.loads((backup/'receipt.json').read_text())
   assert all(sha(Path('/')/f['path'])==f['new_sha256'] for f in receipt['files']),'Files changed since that update; later changes preserved'
   for f in receipt['files']:
    dst=Path('/')/f['path'];tmp=dst.with_name(dst.name+'.bng-revert');shutil.copy2(backup/f['path'],tmp);os.replace(tmp,dst)
   for unit in receipt['restart']:subprocess.run(['systemctl','restart',unit],check=True,timeout=90)
   print('Rollback complete');return
  config=json.loads(CONFIG.read_text());repo=config['repository'];assert re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo)
  suffix='/releases/tags/'+a.tag if a.tag else '/releases/latest'
  release=request('https://api.github.com/repos/'+repo+suffix)
  assert not release['draft'] and not release['prerelease'],'Only published stable releases are accepted'
  with tempfile.TemporaryDirectory(prefix='bng-update-',dir=STATE) as temp:
   directory=Path(temp);data,assets=manifest(release,directory)
   affected={ALLOWED[f['path']] for f in data['files']};restart=sorted(u for u in affected if u and u!='PPPOE')
   if 'PPPOE' in affected:
    assert a.action=='check' or a.allow_session_reconnects,'Accel-PPP update requires --allow-session-reconnects and will reconnect subscribers'
    units=subprocess.check_output(['systemctl','list-units','--plain','--no-legend','--state=active','isp-pppoe-server-*.service'],text=True)
    restart += [line.split()[0] for line in units.splitlines() if line.split() and re.fullmatch(r'isp-pppoe-server-\d+\.service',line.split()[0])]
   if 'isp-dashboard.service' in restart:restart.insert(0,'isp-dashboard-config.service')
   print(json.dumps({'release':data['tag'],'repository':repo,'files':[f['path'] for f in data['files']],'restart':restart}))
   if a.action=='check':return
   assert shutil.disk_usage(STATE).free>256*1024*1024,'Insufficient free disk space for a safe update'
   assert input('Type APPLY '+data['tag']+' to continue: ').strip()=='APPLY '+data['tag'],'Cancelled'
   archive=directory/'bng-software.tar.gz';archive.write_bytes(request(assets['bng-software.tar.gz']['url'],True))
   assert sha(archive)==data['archive_sha256'],'Archive checksum failed'
   payload=directory/'payload';payload.mkdir()
   with tarfile.open(archive) as tf:
    members=tf.getmembers();assert len(members)==len(data['files']) and sum(m.size for m in members)<=128*1024*1024
    assert {m.name for m in members}=={f['path'] for f in data['files']}
    assert all(m.isfile() and not m.issym() and not m.islnk() and m.name in ALLOWED for m in members)
    tf.extractall(payload,filter='data')
   backup=STATE/'backups'/data['tag'];assert not backup.exists(),'This version already has a backup'
   before={};files=[]
   for f in data['files']:
    src=payload/f['path'];dst=Path('/')/f['path'];assert sha(src)==f['sha256'] and dst.is_file() and not dst.is_symlink()
    before[f['path']]=sha(dst);saved=backup/f['path'];saved.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dst,saved)
    files.append({'path':f['path'],'old_sha256':before[f['path']],'new_sha256':f['sha256']})
   (backup/'receipt.json').write_text(json.dumps({'files':files,'restart':restart,'created':time.time()}))
   try:
    for f in data['files']:
     dst=Path('/')/f['path'];assert sha(dst)==before[f['path']],'Operator changed a file during update'
     tmp=dst.with_name(dst.name+'.bng-update');shutil.copy2(payload/f['path'],tmp);tmp.chmod(f['mode']);os.replace(tmp,dst)
    for unit in restart:
     subprocess.run(['systemctl','restart',unit],check=True,timeout=90);subprocess.run(['systemctl','is-active','--quiet',unit],check=True)
   except BaseException:
    for f in files:
     dst=Path('/')/f['path']
     if sha(dst)==f['new_sha256']:
      tmp=dst.with_name(dst.name+'.bng-recovery');shutil.copy2(backup/f['path'],tmp);os.replace(tmp,dst)
    for unit in restart:subprocess.run(['systemctl','restart',unit],check=False)
    raise
   print('Update installed; configuration preserved. Rollback: bng-update rollback --tag '+data['tag'])
if __name__=='__main__':
 try:main()
 except (AssertionError,ValueError,KeyError,subprocess.CalledProcessError,urllib.error.URLError) as e:print('Update stopped: '+str(e),file=sys.stderr);sys.exit(1)

#!/usr/bin/python3
"""Signed maintenance helper for clone installs missing the PPPoE log directory.
No subscriber settings, addresses, rates, quotas or PPPoE services are changed.
"""
import argparse,hashlib,json,os,subprocess,time
from pathlib import Path
UNIT='isp-dashboard-config.service'
DROP=Path('/etc/systemd/system/'+UNIT+'.d/30-clone-log-directory.conf')
LOG=Path('/var/log/accel-ppp')
TEXT='[Service]\nLogsDirectory=accel-ppp\nLogsDirectoryMode=0750\n'
STATE=Path('/var/lib/bng-release/agent-log-repair')
def output(args):return subprocess.check_output(args,text=True).strip()
def main():
 p=argparse.ArgumentParser();p.add_argument('action',choices=['check','apply','rollback'],default='check',nargs='?');a=p.parse_args()
 assert os.geteuid()==0,'Run as root';os.umask(0o077)
 paths=output(['systemctl','show',UNIT,'-p','ReadWritePaths','--value']).split();assert str(LOG) in paths,'Expected BNG configuration-agent service was not found'
 assert not DROP.is_symlink() and not LOG.is_symlink(),'Refusing a symlink at a managed path'
 if a.action=='check':print(json.dumps({'directory_missing':not LOG.is_dir(),'managed_dropin':DROP.exists(),'agent':output(['systemctl','show',UNIT,'-p','ActiveState','--value'])}));return
 if a.action=='rollback':
  receipt=json.loads((STATE/'receipt.json').read_text());assert receipt['created_dropin'] and DROP.is_file() and DROP.read_text()==TEXT,'Managed drop-in changed; inspect before rollback'
  DROP.unlink();subprocess.run(['systemctl','daemon-reload'],check=True);print('Removed owned persistence drop-in. Existing log files and directory were retained.');return
 assert not DROP.exists() or DROP.read_text()==TEXT,'Existing persistence drop-in differs; inspect before repair'
 created=not DROP.exists();STATE.mkdir(parents=True,exist_ok=True);STATE.chmod(0o700)
 if created:
  DROP.parent.mkdir(parents=True,exist_ok=True)
  fd=os.open(DROP,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o644)
  with os.fdopen(fd,'w') as f:f.write(TEXT);f.flush();os.fsync(f.fileno())
  DROP.chmod(0o644)
 subprocess.run(['systemctl','daemon-reload'],check=True)
 # LogsDirectory is created by systemd before it builds the service namespace.
 subprocess.run(['systemctl','restart',UNIT],check=True)
 for _ in range(20):
  if output(['systemctl','show',UNIT,'-p','ActiveState','--value'])=='active' and Path('/run/isp-dashboard-config/agent.sock').exists():break
  time.sleep(1)
 assert LOG.is_dir() and output(['systemctl','show',UNIT,'-p','ActiveState','--value'])=='active','Agent did not recover; inspect its journal'
 previous=json.loads((STATE/'receipt.json').read_text()) if (STATE/'receipt.json').exists() else {}
 receipt={'created_dropin':created or previous.get('created_dropin',False),'dropin_sha256':hashlib.sha256(TEXT.encode()).hexdigest(),'at':time.time(),'agent':'active','pppoe_restarts':0}
 (STATE/'receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt))
if __name__=='__main__':main()

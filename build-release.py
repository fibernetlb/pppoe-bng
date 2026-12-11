#!/usr/bin/python3
"""Create a signed software-only release from an installed BNG, never its settings."""
import argparse,hashlib,io,json,os,subprocess,tarfile
from pathlib import Path
ALLOWED=['opt/isp-dashboard/isp-dashboard','opt/accel-ppp/1.15.0/sbin/accel-pppd','opt/accel-ppp/1.15.0/bin/accel-cmd']
p=argparse.ArgumentParser();p.add_argument('--tag',required=True);p.add_argument('--source',type=Path,default=Path('/'));p.add_argument('--key',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--include-accel',action='store_true');a=p.parse_args()
os.umask(0o077);a.out.mkdir(parents=True,exist_ok=False);paths=ALLOWED if a.include_accel else ALLOWED[:1]
archive=a.out/'bng-software.tar.gz';files=[]
with tarfile.open(archive,'w:gz') as tf:
 for name in paths:
  source=a.source/name;data=source.read_bytes();info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o755;tf.addfile(info,io.BytesIO(data));files.append({'path':name,'mode':0o755,'sha256':hashlib.sha256(data).hexdigest()})
manifest={'tag':a.tag,'architecture':'x86_64','kernel':os.uname().release,'files':files,'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest()}
(a.out/'bng-manifest.json').write_text(json.dumps(manifest,sort_keys=True,separators=(',',':')))
subprocess.run(['openssl','pkeyutl','-sign','-inkey',str(a.key),'-rawin','-in',str(a.out/'bng-manifest.json'),'-out',str(a.out/'bng-manifest.sig')],check=True)
print(json.dumps({'release':a.tag,'software_files':len(files),'configuration_files':0,'output':str(a.out)}))

import contextlib,importlib.util,io,json,sys,tempfile
from pathlib import Path
spec=importlib.util.spec_from_file_location('repair',Path(__file__).with_name('bng-repair-agent.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
checks=0
with tempfile.TemporaryDirectory(prefix='bng-repair-safety-') as td:
 root=Path(td);m.DROP=root/'units/agent.service.d/logs.conf';m.LOG=root/'logs';m.STATE=root/'state';calls=[]
 m.os.geteuid=lambda:0;m.time.sleep=lambda _:None
 m.output=lambda args:str(m.LOG) if 'ReadWritePaths' in args else 'active'
 def fake_run(args,**kw):
  assert args in [['systemctl','daemon-reload'],['systemctl','restart',m.UNIT]],'Unexpected command';calls.append(args)
  if 'restart' in args:m.LOG.mkdir(exist_ok=True)
 m.subprocess.run=fake_run
 def run(action):
  sys.argv=['bng-repair-agent.py',action]
  with contextlib.redirect_stdout(io.StringIO()):m.main()
 run('check');assert not calls and not m.DROP.exists();checks+=1
 run('apply');assert m.DROP.read_text()==m.TEXT and m.LOG.is_dir();checks+=1
 run('apply');assert json.loads((m.STATE/'receipt.json').read_text())['created_dropin'];checks+=1
 (m.LOG/'existing.log').write_text('preserve')
 run('rollback');assert not m.DROP.exists() and (m.LOG/'existing.log').read_text()=='preserve';checks+=1
 m.DROP.write_text('operator settings');calls.clear()
 try:run('apply')
 except AssertionError:pass
 else:raise AssertionError('Overwrote operator drop-in')
 assert not calls and m.DROP.read_text()=='operator settings';checks+=1
 m.DROP.unlink();m.DROP.symlink_to(root/'external')
 try:run('apply')
 except AssertionError:pass
 else:raise AssertionError('Followed symlink')
 assert not calls and not (root/'external').exists();checks+=1
 m.DROP.unlink();m.output=lambda _: '/unrelated/service/path'
 try:run('apply')
 except AssertionError:pass
 else:raise AssertionError('Modified an unrelated service')
 assert not calls;checks+=1
print(json.dumps({'passed':True,'checks':checks,'real_service_commands':0,'tested':['read_only_check','scoped_apply','idempotence','rollback_preserves_logs','operator_settings_preserved','symlink_rejected','unrelated_unit_rejected']}))

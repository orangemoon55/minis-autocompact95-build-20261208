#!/usr/bin/env python3
"""Verify the frozen checkout, source-mode boundaries and pinned gitlinks."""
import hashlib,json,os,pathlib,stat,subprocess
root=pathlib.Path(__file__).resolve().parent.parent
manifest=json.loads((root/'autocompact95-build/BUILD_INPUTS.json').read_text())
verified=[]
for item in manifest['files']:
 p=root/item['path']
 if item['mode']=='120000':
  assert p.is_symlink(),item['path'];data=os.readlink(p).encode()
 else:
  assert p.is_file() and not p.is_symlink(),item['path'];data=p.read_bytes()
  executable=bool(p.stat().st_mode&stat.S_IXUSR)
  assert executable==(item['mode']=='100755'),item['path']
 sha=hashlib.sha256(data).hexdigest();assert sha==item['sha256'],item['path']
 verified.append(item['path'])
for item in manifest['gitlinks']:
 actual=subprocess.check_output(['git','ls-tree','HEAD','--',item['path']],cwd=root,text=True).strip()
 assert actual.split()[:3]==['160000','commit',item['sha']],actual
checkout=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
record={'git_commit':checkout,'verified_files':len(verified),'gitlinks':manifest['gitlinks'],'native_changes':manifest['native_changes'],'source_input_sha256':hashlib.sha256((root/'autocompact95-build/BUILD_INPUTS.json').read_bytes()).hexdigest(),'runtime_tests':'NOT RUN'}
out=root/'out';out.mkdir(exist_ok=True)
(out/'SOURCE_VERIFICATION.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))

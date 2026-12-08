#!/usr/bin/env python3
"""Reject signed/non-device output and package a sign-it-yourself IPA."""
import hashlib,json,pathlib,plistlib,shutil,struct,subprocess,sys,zipfile

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def commands(data,offset=0):
 magic=data[offset:offset+4]
 if magic in [b'\xca\xfe\xba\xbe',b'\xca\xfe\xba\xbf']:
  n=struct.unpack_from('>I',data,offset+4)[0]; sz=32 if magic[-1]==191 else 20
  found=[]
  for i in range(n):
   base=offset+8+i*sz
   off=struct.unpack_from('>Q' if sz==32 else '>I',data,base+8)[0]
   found+=commands(data,offset+off)
  return found
 if magic not in [b'\xcf\xfa\xed\xfe',b'\xce\xfa\xed\xfe']:return []
 cpu=struct.unpack_from('<I',data,offset+4)[0]
 n=struct.unpack_from('<I',data,offset+16)[0]; at=offset+(32 if magic[0]==207 else 28);signed=False;platforms=[]
 for _ in range(n):
  cmd,size=struct.unpack_from('<II',data,at);assert size>=8 and at+size<=len(data)
  signed|=cmd==0x1d
  if cmd==0x32:platforms.append(struct.unpack_from('<I',data,at+8)[0])
  elif cmd in (0x24,0x25,0x2f,0x30):platforms.append({0x24:1,0x25:2,0x2f:3,0x30:4}[cmd])
  at+=size
 return [{'cpu':cpu,'code_signature_command':signed,'platforms':platforms}]

def main():
 app=pathlib.Path(sys.argv[1]).resolve(); out=pathlib.Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
 assert app.name=='Minis.app' and app.is_dir()
 info=plistlib.loads((app/'Info.plist').read_bytes());assert info.get('CFBundleIdentifier')=='com.openminis.app'
 assert info.get('DTPlatformName')=='iphoneos',info.get('DTPlatformName')
 bundles=sorted([p for p in app.rglob('*') if p.is_dir() and p.suffix in ['.framework','.appex','.app']],key=lambda p:len(p.parts),reverse=True)+[app]
 removals=[]
 for p in bundles:
  r=subprocess.run(['codesign','--remove-signature',str(p)],capture_output=True,text=True)
  removals.append({'path':str(p.relative_to(app.parent)),'exit_status':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
 for p in list(app.rglob('_CodeSignature')):
  if p.is_dir():shutil.rmtree(p)
  else:p.unlink()
 for p in list(app.rglob('embedded.mobileprovision')):p.unlink()
 binaries=[]
 for p in app.rglob('*'):
  if not p.is_file() or p.is_symlink():continue
  with p.open('rb') as f:magic=f.read(4)
  if magic not in [b'\xcf\xfa\xed\xfe',b'\xce\xfa\xed\xfe',b'\xca\xfe\xba\xbe',b'\xca\xfe\xba\xbf']:continue
  slices=commands(p.read_bytes());assert slices,str(p)
  assert all(not x['code_signature_command'] for x in slices),str(p)
  assert all(x['cpu']==0x100000c and x['platforms'] and set(x['platforms'])=={2} for x in slices),str(p)
  binaries.append({'path':str(p.relative_to(app)),'slices':slices,'sha256':sha(p),'bytes':p.stat().st_size})
 assert any(x['path']==info['CFBundleExecutable'] for x in binaries)
 assert len(list((app/'PlugIns').glob('*.appex')))==3,'expected three upstream extensions'
 frameworks={p.name for p in (app/'Frameworks').glob('*.framework')}
 assert {'FFmpeg.framework','libavcodec.framework','libavformat.framework','libavutil.framework','libavfilter.framework','libswresample.framework','libswscale.framework','RealTimeCutVADCXXLibrary.framework'}<=frameworks,frameworks
 assert (app/'RootfsPatch.bundle/manifest.plist').is_file()
 assert (app/'alpine-rootfs.zip').is_file()
 stage=out/'ipa-stage';assert not stage.exists()
 (stage/'Payload').mkdir(parents=True);shutil.copytree(app,stage/'Payload'/app.name,symlinks=True)
 ipa=out/'Minis-AutoCompact95-unsigned.ipa'
 subprocess.run(['ditto','-c','-k','--sequesterRsrc','--keepParent','Payload',str(ipa)],cwd=stage,check=True)
 with zipfile.ZipFile(ipa) as z:
  assert z.testzip() is None
  assert 'Payload/Minis.app/Info.plist' in z.namelist()
  assert plistlib.loads(z.read('Payload/Minis.app/Info.plist'))==info
  assert not any('/_CodeSignature/' in x or x.endswith('/embedded.mobileprovision') for x in z.namelist())
  for binary in binaries:
   data=z.read('Payload/Minis.app/'+binary['path'])
   assert hashlib.sha256(data).hexdigest()==binary['sha256'],binary['path']
   assert commands(data)==binary['slices'],binary['path']
 report={'ipa':ipa.name,'bytes':ipa.stat().st_size,'sha256':sha(ipa),'bundle_id':info['CFBundleIdentifier'],'version':info.get('CFBundleShortVersionString'),'build':info.get('CFBundleVersion'),'platform':info.get('DTPlatformName'),'minimum_os':info.get('MinimumOSVersion'),'strict_unsigned':True,'signing_and_installation':'not performed; user must sign separately','native_runtime_tests':'NOT RUN','native_threshold95_active_on_current_app':False,'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'mach_o':binaries,'signature_removal':removals}
 (out/'IPA_VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
 (out/'SHA256SUMS').write_text(sha(ipa)+'  '+ipa.name+'\n')
 shutil.rmtree(stage)
 print(json.dumps({k:v for k,v in report.items() if k not in ['mach_o','signature_removal']},indent=2))
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Select a hosted-runner Xcode with an iOS >=26.2 SDK, or fail explicitly."""
import glob,json,os,pathlib,re,subprocess
candidates=[]
for app in glob.glob('/Applications/Xcode*.app'):
 dev=pathlib.Path(app)/'Contents/Developer'
 env=os.environ.copy();env['DEVELOPER_DIR']=str(dev)
 try:
  sdk=subprocess.check_output(['xcrun','--sdk','iphoneos','--show-sdk-version'],env=env,stderr=subprocess.STDOUT,text=True).strip()
  key=tuple(int(x) for x in sdk.split('.'))
  xcode=subprocess.check_output(['xcodebuild','-version'],env=env,text=True).strip()
  if key>=(26,2):candidates.append((key,str(dev),sdk,xcode))
 except subprocess.CalledProcessError:continue
assert candidates,'No installed Xcode provides the required iOS 26.2+ SDK'
# Prefer the audited Xcode 26.2 build; a newer supported SDK is a fallback only.
candidates.sort(key=lambda x:(x[0]!=(26,2),x[0],x[1]));key,dev,sdk,xcode=candidates[0]
if 'GITHUB_OUTPUT' in os.environ:
 with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('sdk='+sdk+'\n')
with open(os.environ['GITHUB_ENV'],'a') as f:f.write('DEVELOPER_DIR='+dev+'\n')
out=pathlib.Path('out');out.mkdir(exist_ok=True)
record={'developer_dir':dev,'iphoneos_sdk':sdk,'xcode':xcode,'uname':subprocess.check_output(['uname','-a'],text=True).strip(),'all_eligible':[{'sdk':x[2],'developer_dir':x[1]} for x in candidates]}
(out/'TOOLCHAIN.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))

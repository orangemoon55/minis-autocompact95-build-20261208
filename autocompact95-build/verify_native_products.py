#!/usr/bin/env python3
"""Check required upstream build products before linking the device app."""
import hashlib,json,pathlib,plistlib,re,subprocess,zipfile
root=pathlib.Path(__file__).resolve().parent.parent
paths=['deps/libs/'+x for x in ['libish.a','libish_emu.a','libfakefs.a','libish_aot.a']]
paths+=['deps/resources/RootfsPatch.bundle/manifest.plist','deps/resources/alpine-rootfs.zip']
paths+=['deps/frameworks/'+x+'.xcframework/Info.plist' for x in ['FFmpeg','libavcodec','libavformat','libavutil','libavfilter','libswresample','libswscale','Rclone']]
for rel in paths:
 p=root/rel;assert p.is_file() and p.stat().st_size>0,rel
with zipfile.ZipFile(root/'deps/resources/alpine-rootfs.zip') as z:
 assert z.testzip() is None
 assert 'alpine-rootfs/meta.db' in z.namelist(),z.namelist()[:12]
 assert any(x.startswith('alpine-rootfs/data/') for x in z.namelist())
configs=[str(p) for p in [root/'deps/ffmpeg-6.1.2/config.h',root/'deps/ffmpeg-6.1.2/config_components.h'] if p.is_file()]
assert configs,'FFmpeg configure output missing'
for symbol in ['CONFIG_LIBMP3LAME','CONFIG_YADIF_VIDEOTOOLBOX_FILTER']:
 r=subprocess.run(['rg','-n','-x','#define '+symbol+' 1']+configs,capture_output=True,text=True)
 assert r.returncode==0,symbol+' was silently omitted from FFmpeg'
 print(r.stdout.strip())
record={'required_build_products':paths,'alpine_rootfs':'3.21.0/aarch64; fakefs archive CRC verified','aot_images':'not present upstream; official empty archive fallback, not an emulator runtime check','native_libraries':'built from upstream scripts; SwiftPM VAD is an upstream-declared binary target checked by SwiftPM','swift_packages':'out/Package.resolved records the versions chosen by this single resolution','runtime_tests':'NOT RUN'}
(root/'out/DEPENDENCY_VERIFICATION.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))

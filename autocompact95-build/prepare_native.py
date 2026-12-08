#!/usr/bin/env python3
"""Only clean disposable runner build inputs; never publish stale .o/.lo binaries."""
import json,pathlib
root=pathlib.Path(__file__).resolve().parent.parent
manifest=json.loads((root/'autocompact95-build/BUILD_INPUTS.json').read_text())
removed=[]
for item in manifest['files']:
 rel=pathlib.PurePosixPath(item['path'])
 if not rel.parts[:2]==('deps','lame-3.100'):continue
 if rel.suffix in ('.o','.lo','.la','.lai','.a','.dylib') or '.libs' in rel.parts or '.deps' in rel.parts:
  p=root/rel
  if p.is_file() or p.is_symlink():p.unlink();removed.append(str(rel))
out=root/'out';out.mkdir(exist_ok=True)
(out/'REMOVED_STALE_LAME_OBJECTS.json').write_text(json.dumps({'removed':removed,'scope':'ephemeral runner worktree only; source frozen before cleanup','count':len(removed)},indent=2)+'\n')
print('Removed stale upstream-generated LAME objects:',len(removed))

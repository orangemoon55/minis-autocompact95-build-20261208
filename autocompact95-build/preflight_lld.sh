#!/bin/bash
set -euo pipefail
if command -v brew >/dev/null 2>&1; then
  LLVM_PREFIX="$(brew --prefix llvm)"
  LLD_PREFIX="$(brew --prefix lld)"
  CLANG="$LLVM_PREFIX/bin/clang"
  LLD="$LLD_PREFIX/bin/ld.lld"
  READELF="$LLVM_PREFIX/bin/llvm-readelf"
else
  CLANG="$(command -v clang || command -v clang-15)"
  LLD="$(command -v ld.lld)"
  READELF="$(command -v llvm-readelf || command -v llvm-readelf-15 || command -v readelf)"
fi
test -x "$CLANG"
test -x "$LLD"
test -x "$READELF"
TMP="${RUNNER_TEMP:-${TMPDIR:-/tmp}}/auto-compact95-lld-preflight"
rm -rf "$TMP"
mkdir -p "$TMP"
printf '%s\n' 'int vdso_probe(void) { return 95; }' > "$TMP/probe.c"
"$CLANG" --version
"$LLD" --version
"$CLANG" -target aarch64-linux-gnu -fuse-ld=lld -nostdlib -shared -fPIC -ffreestanding -Wl,--hash-style,sysv -o "$TMP/libprobe.so" "$TMP/probe.c"
"$READELF" -h "$TMP/libprobe.so" > "$TMP/elf-header.txt"
"$READELF" -l "$TMP/libprobe.so" > "$TMP/elf-program-headers.txt"
python3 - "$TMP/libprobe.so" <<'PY'
import pathlib,struct,sys
data=pathlib.Path(sys.argv[1]).read_bytes()
assert data[:6]==b'\x7fELF\x02\x01','not little-endian ELF64'
etype,machine=struct.unpack_from('<HH',data,16)
assert (etype,machine)==(3,183),(etype,machine)
phoff=struct.unpack_from('<Q',data,32)[0]
entsize,count=struct.unpack_from('<HH',data,54)
assert entsize>=56 and phoff+entsize*count<=len(data),'invalid program headers'
assert any(struct.unpack_from('<I',data,phoff+i*entsize)[0]==1 for i in range(count)),'missing LOAD'
print('ELF64 AArch64 shared-object checks: PASS')
PY
printf 'LLD_PREFLIGHT_PASS target=aarch64-linux-gnu output=%s\n' "$TMP/libprobe.so"
cat "$TMP/elf-header.txt"
cat "$TMP/elf-program-headers.txt"

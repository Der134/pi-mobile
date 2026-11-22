"""Offline Android arm64 candidate builder. Inputs must be independently verified first.

No installation, downloading, deployment, or changes to the source tree. See README.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

required = ['C2_AST_SOURCE', 'C2_AST_COMMIT', 'C2_AST_LOCK_SHA256', 'C2_RUST_VERSION',
            'C2_CARGO', 'C2_RUSTC', 'C2_BUILD_OUTPUT', 'C2_CARGO_HOME']
missing = [name for name in required if not os.environ.get(name)]
if missing:
    raise SystemExit('Missing required, independently verified inputs: ' + ', '.join(missing))
source = Path(os.environ['C2_AST_SOURCE']).resolve(strict=True)
out = Path(os.environ['C2_BUILD_OUTPUT']).resolve()
if out.exists():
    raise SystemExit('Refusing existing output directory')
out.mkdir(parents=True)
ndk = Path(os.environ.get('C2_NDK', r'D:\Android\sdk\ndk\28.2.13676358')).resolve(strict=True)
expected_commit = os.environ['C2_AST_COMMIT'].lower()
expected_lock = os.environ['C2_AST_LOCK_SHA256'].lower()
if not re.fullmatch('[a-f0-9]{40}', expected_commit) or not re.fullmatch('[a-f0-9]{64}', expected_lock):
    raise SystemExit('Commit must be 40 hex and Cargo.lock hash 64 hex')
manifest = source / 'crates/cli/Cargo.toml'
lock = source / 'Cargo.lock'
if not manifest.is_file() or not lock.is_file():
    raise SystemExit('Missing official source manifest or Cargo.lock')
if hashlib.sha256(lock.read_bytes()).hexdigest() != expected_lock:
    raise SystemExit('Cargo.lock hash mismatch')
bindir = ndk / 'toolchains/llvm/prebuilt/windows-x86_64/bin'
env = dict(os.environ)
env.update({'CARGO_TARGET_DIR':str(out/'target'), 'CARGO_HOME':str(Path(os.environ['C2_CARGO_HOME']).resolve(strict=True)),
            'CARGO_NET_OFFLINE':'true', 'RUSTC':str(Path(os.environ['C2_RUSTC']).resolve(strict=True)),
            'CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER':str(bindir/'clang.exe'),
            'CC_aarch64_linux_android':str(bindir/'aarch64-linux-android24-clang.cmd'),
            'AR_aarch64_linux_android':str(bindir/'llvm-ar.exe'),
            'CARGO_TARGET_AARCH64_LINUX_ANDROID_RUSTFLAGS':'-C link-arg=--target=aarch64-linux-android24'})
(out/'build-inputs.json').write_text(json.dumps({'source':str(source),'commit':expected_commit,
    'lock_sha256':expected_lock,'ndk':str(ndk),'required_rust':os.environ['C2_RUST_VERSION'],
    'environment':{k:env[k] for k in ['CARGO_TARGET_DIR','CARGO_HOME','CARGO_NET_OFFLINE','RUSTC',
      'CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER','CC_aarch64_linux_android','AR_aarch64_linux_android','CARGO_TARGET_AARCH64_LINUX_ANDROID_RUSTFLAGS']}},indent=2),encoding='utf-8')
records = []
def run(name, argv):
    try:
        p = subprocess.run(argv, cwd=source, env=env, capture_output=True, timeout=1800)
        code, stdout, stderr = p.returncode, p.stdout, p.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        code, stdout, stderr = None, getattr(e, 'stdout', None) or b'', str(e).encode('utf-8')
    (out/(name+'.stdout')).write_bytes(stdout)
    (out/(name+'.stderr')).write_bytes(stderr)
    records.append({'name':name,'cwd':str(source),'argv':list(map(str,argv)),'exit':code})
    (out/'commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
    if code != 0: raise SystemExit(name+' failed; inspect recorded output')
    return stdout.decode('utf-8',errors='replace').strip()
head = run('head',['git','rev-parse','HEAD'])
tag = run('tag',['git','rev-parse','refs/tags/0.51.0^{commit}'])
if head.lower() != expected_commit or tag.lower() != expected_commit: raise SystemExit('HEAD/tag/verified commit mismatch')
if run('status',['git','status','--porcelain=v1']): raise SystemExit('Source checkout is dirty')
rust = run('rustc',[os.environ['C2_RUSTC'],'--version'])
if not rust.startswith('rustc '+os.environ['C2_RUST_VERSION']+' '): raise SystemExit('Rust version mismatch')
run('cargo',[os.environ['C2_CARGO'],'--version'])
run('metadata',[os.environ['C2_CARGO'],'metadata','--locked','--offline','--format-version','1','--manifest-path',str(manifest)])
run('build',[os.environ['C2_CARGO'],'build','--locked','--offline','--release','--target','aarch64-linux-android','--manifest-path',str(manifest)])
print('Build command completed; manually identify produced binaries, inspect ELF/needed libraries and verify Android execution. No deployment performed.')
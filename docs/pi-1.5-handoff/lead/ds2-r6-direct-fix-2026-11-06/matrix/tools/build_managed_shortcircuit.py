from pathlib import Path
import json,zipfile,hashlib,sys,tarfile,io

base=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06')
source=Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/lens-source/package/npm/node_modules/pi-lens/dist/index.js')
apk=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk')
with zipfile.ZipFile(apk) as z:
    b=z.read('assets/flutter_assets/assets/engine/lens-assets-manifest.json')
    tb=z.read('assets/flutter_assets/assets/engine/lens-assets.tgz')
with tarfile.open(fileobj=io.BytesIO(tb),mode='r:gz') as t:
    names=t.getnames()
    print('archive suffix matches', [n for n in names if n.endswith('npm/node_modules/pi-lens/dist/index.js')])
    name=next(n for n in names if n.endswith('npm/node_modules/pi-lens/dist/index.js'))
    original=t.extractfile(name).read()
    print('source matches archive:', original==source.read_bytes(), 'sha256:',hashlib.sha256(original).hexdigest())
    assert original==source.read_bytes()
assert hashlib.sha256(b).hexdigest() == '7ed6719dbde0bfde3afdd9ec29e0ae6ebf928f39fa2077cb39c5d1d5ebd0b94d'
manifest=json.loads(b)
tools={k.removeprefix('tools/'):v for k,v in manifest['files'].items() if k.startswith('tools/')}
assert 'node_modules/.bin/tsc' in tools and 'node_modules/.bin/typescript-language-server' in tools
text=source.read_text(encoding='utf8')
assert text.encode('utf8')==original, 'source line-ending conversion would alter unrelated bytes'
needle='async function verifyToolBinary(binPath, onVersionOutput, onTransient, timeoutMs = 1e4, verificationArgs = ["--version"], packageEntryOf, onInconclusive) {'
assert text.count(needle)==1
fn='''
// PiPocket: bound to the tool bytes in the verified v4 asset, not to PATH.
const piPocketToolHashes = HASHES;
function piPocketIsManagedTool(binPath) {
  if (process.platform !== "android" || !process.env.PIPOCKET_LENS_TOOLS_DIR ||
    !["typescript-language-server", "tsc"].some(name => binPath === path53.join(process.env.PIPOCKET_LENS_TOOLS_DIR, "node_modules/.bin", name))) return false;
  if (path53.sep !== "/") return true; // host-only simulation; Android uses POSIX
  try {
    const root = path53.dirname(process.env.PIPOCKET_LENS_TOOLS_DIR);
    const match = root.match(/^\\/data\\/(?:user\\/0|data)\\/(com\\.pipocket\\.pipoc(?:\\.[a-zA-Z0-9_]+)*)\\/files\\/pipocket-lens-assets$/);
    if (!match) return false;
    return __require("node:fs").readFileSync(`/proc/${process.ppid}/cmdline`, "utf8").split("\\0", 1)[0] === match[1];
  } catch { return false; }
}
async function piPocketVerifiedManagedTool(binPath) {
  if (process.platform !== "android") return false;
  const path = await import("node:path");
  const fs = await import("node:fs");
  const crypto = await import("node:crypto");
  const url = await import("node:url");
  const verifiedFiles = [];
  const hashFile = async (name) => {
    const handle = await fs.promises.open(name, fs.constants.O_RDONLY | (fs.constants.O_NOFOLLOW || 0));
    try {
      const before = await handle.stat({bigint:true});
      if (!before.isFile()) throw new Error("not a file");
      const hash = crypto.createHash("sha256");
      for await (const chunk of handle.createReadStream({autoClose:false, highWaterMark:256 * 1024})) hash.update(chunk);
      const after = await handle.stat({bigint:true});
      if (before.dev !== after.dev || before.ino !== after.ino || before.size !== after.size || before.mtimeNs !== after.mtimeNs || before.ctimeNs !== after.ctimeNs) throw new Error("file changed during verification");
      verifiedFiles.push([name, after]);
      return hash.digest("hex");
    } finally { await handle.close(); }
  };
  const tools = process.env.PIPOCKET_LENS_TOOLS_DIR;
  const pkg = process.env.PIPOCKET_LENS_PACKAGE_ROOT;
  if (!tools || !pkg || !path.isAbsolute(tools) || !path.isAbsolute(pkg)) return false;
  const root = path.dirname(tools);
  if (path.basename(root) !== "pipocket-lens-assets" || tools !== path.join(root, "tools") || pkg !== path.join(root, "npm/node_modules/pi-lens")) return false;
  if (path.sep !== "/" && url.fileURLToPath(import.meta.url) !== path.join(pkg, "dist/index.js")) return false;
  if (!["typescript-language-server", "tsc"].some(name => binPath === path.join(tools, "node_modules/.bin", name))) return false;
  try {
    if (path.sep === "/") {
      const canonicalRoot = await fs.promises.realpath(root);
      const match = canonicalRoot.match(/^\\/data\\/(?:user\\/0|data)\\/(com\\.pipocket\\.pipoc(?:\\.[a-zA-Z0-9_]+)*)\\/files\\/pipocket-lens-assets$/);
      if (!match) return false;
      const parentName = (await fs.promises.readFile(`/proc/${process.ppid}/cmdline`, "utf8")).split("\\0", 1)[0];
      if (parentName !== match[1]) return false;
      if (await fs.promises.realpath(tools) !== path.join(canonicalRoot, "tools") || await fs.promises.realpath(pkg) !== path.join(canonicalRoot, "npm/node_modules/pi-lens") || await fs.promises.realpath(url.fileURLToPath(import.meta.url)) !== path.join(canonicalRoot, "npm/node_modules/pi-lens/dist/index.js")) return false;
      if ((await fs.promises.stat(root)).uid !== process.getuid()) return false;
    }
    for (const rel of ["", "tools", "npm", "npm/node_modules", "npm/node_modules/pi-lens", "npm/node_modules/pi-lens/dist"]) {
      if ((await fs.promises.lstat(path.join(root, rel))).isSymbolicLink()) return false;
    }
    for (const [rel, digest] of Object.entries(piPocketToolHashes)) {
      let current = tools;
      for (const piece of rel.split("/")) {
        current = path.join(current, piece);
        if ((await fs.promises.lstat(current)).isSymbolicLink()) return false;
      }
      if (!(await fs.promises.stat(current)).isFile() || await hashFile(current) !== digest) return false;
    }
    const pending = [[tools, ""]];
    const allowedLinks = [];
    while (pending.length) {
      const [dir, prefix] = pending.pop();
      for (const entry of await fs.promises.readdir(dir, {withFileTypes:true})) {
        const rel = prefix ? `${prefix}/${entry.name}` : entry.name;
        const full = path.join(dir, entry.name);
        if (entry.isSymbolicLink()) {
          if (!["node_modules/.bin/ast-grep", "node_modules/.bin/sg"].includes(rel)) return false;
          const target = await fs.promises.readlink(full);
          if (!path.isAbsolute(target) || path.basename(target) !== "libast_grep.so") return false;
          allowedLinks.push(target);
        } else if (entry.isDirectory()) pending.push([full, rel]);
        else if (!entry.isFile() || !Object.hasOwn(piPocketToolHashes, rel)) return false;
      }
    }
    if (path.sep === "/" && allowedLinks.length !== 2) return false;
    if (allowedLinks.length) {
      const native = path.join(path.dirname(process.execPath), "libast_grep.so");
      if (allowedLinks.length !== 2 || allowedLinks.some(target => target !== native)) return false;
      if (await hashFile(native) !== "ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def") return false;
    }
    const server = JSON.parse(await fs.promises.readFile(path.join(tools, "node_modules/typescript-language-server/package.json"), "utf8"));
    const compiler = JSON.parse(await fs.promises.readFile(path.join(tools, "node_modules/typescript/package.json"), "utf8"));
    if (server.version !== "5.3.0" || compiler.version !== "5.9.3") return false;
    for (const [name, expected] of verifiedFiles) {
      const current = await fs.promises.lstat(name, {bigint:true});
      if (!current.isFile() || current.dev !== expected.dev || current.ino !== expected.ino || current.size !== expected.size || current.mtimeNs !== expected.mtimeNs || current.ctimeNs !== expected.ctimeNs) return false;
    }
    return path.basename(binPath) === "tsc" ? compiler.version : server.version;
  } catch { return false; }
}
'''.replace('HASHES',json.dumps(tools,separators=(',',':')))
text=text.replace(needle,fn+'\n'+needle+'''
  if (piPocketIsManagedTool(binPath)) {
    const version = await piPocketVerifiedManagedTool(binPath);
    if (!version) throw new Error("PiPocket managed tool integrity verification failed");
    onVersionOutput?.(version);
    return true;
  }''',1)
local='  const localBase = path53.join(TOOLS_DIR, "node_modules", ".bin", tool.binaryName || tool.id);'
idx=text.index('async function getToolPathResolved(toolId, onTransient, storeOnly) {')
assert local in text[idx:]
prefix,text=text[:idx],text[idx:]
text=prefix+text.replace(local,local+'''
  if (piPocketIsManagedTool(localBase)) {
    await verifyToolBinary(localBase, recordVersion, onTransient, getToolVerificationTimeout(tool), tool.checkArgs, packageEntryVerification(tool));
    return localBase;
  }''',1)
ensure='async function ensureToolResolved(toolId, opts) {'
assert text.count(ensure)==1
text=text.replace(ensure,ensure+'''
  const managedPath = path53.join(TOOLS_DIR, "node_modules", ".bin", toolId === "typescript" ? "tsc" : toolId);
  const skipManagedProbeCache = !opts?.forceReinstall && (toolId === "typescript-language-server" || toolId === "typescript") && piPocketIsManagedTool(managedPath);
''',1)
idx=text.index(ensure)
prefix,text=text[:idx],text[idx:]
assert '  const cached = resolvedPathCache.get(toolId);' in text
text=prefix+text.replace('  const cached = resolvedPathCache.get(toolId);','  const cached = skipManagedProbeCache ? void 0 : resolvedPathCache.get(toolId);',1).replace('  const diskCached = await checkProbeCache(toolId);','  const diskCached = skipManagedProbeCache ? void 0 : await checkProbeCache(toolId);',1)
out=base/'shortcircuit-candidate.js'
out.write_text(text,encoding='utf8',newline='\n')
print(json.dumps({'candidate':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'toolsCount':len(tools),'manifestSha256':hashlib.sha256(b).hexdigest()}))

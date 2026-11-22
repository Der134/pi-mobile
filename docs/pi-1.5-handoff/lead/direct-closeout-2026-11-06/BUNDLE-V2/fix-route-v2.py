from pathlib import Path
import difflib
import hashlib
import json
import subprocess

out=Path(__file__).resolve().parent
engine=Path(json.loads((out/'TEMP.json').read_text())['engine'])
relative='dist/core/package-manager.js'
target=engine/relative
before=target.read_bytes()
assert hashlib.sha256(before).hexdigest()=='1e3f5dd48cc8a0dd724a71cbcb5666438c711eef6626c23de3aa257f1722a976'
text=before.decode('utf8')
start=text.index('                const bundledLens = process.platform === "android"')
end=text.index('                const needsInstall = ',start)
old=text[start:end]
new='''                const bundledPackagesRoot = process.platform === "android"
                    ? getEnv().PIPOCKET_BUNDLED_PACKAGES_ROOT : undefined;
                const bundledLens = process.platform === "android" && parsed.name === "pi-lens"
                    ? getEnv().PIPOCKET_LENS_PACKAGE_ROOT : undefined;
                const bundledPath = bundledLens ?? (bundledPackagesRoot ? join(bundledPackagesRoot, parsed.name) : undefined);
                let managedBundled = false;
                if (bundledPath && existsSync(join(bundledPath, "package.json"))) {
                    const bundled = JSON.parse(readFileSync(join(bundledPath, "package.json"), "utf-8"));
                    if (bundledLens && (bundled.name !== "pi-lens" || bundled.version !== "4.4.8"))
                        throw new Error("Invalid bundled pi-lens 4.4.8");
                    const installedVersion = this.getInstalledNpmVersion(installedPath);
                    const bundledVersionMatches = valid(bundled.version) && (!parsed.version ||
                        (parsed.range && satisfies(bundled.version, parsed.range)));
                    const preserveInstalledVersion = !parsed.pinned && installedVersion && installedVersion !== bundled.version &&
                        (!parsed.version || (parsed.range && satisfies(installedVersion, parsed.range)));
                    if (bundled.name === parsed.name && bundledVersionMatches && !preserveInstalledVersion) {
                        const pathSelections = [
                            [this.settingsManager.getGlobalSettings().extensions ?? [], this.agentDir],
                            [this.settingsManager.getProjectSettings().extensions ?? [], join(this.cwd, CONFIG_DIR_NAME)],
                        ];
                        const customPath = pathSelections.some(([entries, base]) => entries.some((entry) => {
                            if (typeof entry !== "string") return false;
                            const target = this.resolvePathFromBase(entry.replace(/^[+!-]/, ""), base);
                            const rel = relative(installedPath, target);
                            return rel === "" || (rel !== ".." && !rel.startsWith(`..${sep}`) && !isAbsolute(rel));
                        })) || RESOURCE_TYPES.some((type) => (filter?.[type] ?? []).some((entry) =>
                            isAbsolute(entry.replace(/^[+!-]/, ""))));
                        if (!customPath) {
                            installedPath = bundledPath;
                            managedBundled = true;
                        }
                    }
                }
'''
assert text.count(old)==1
after=text.replace(old,new).replace('if (!needsInstall && !managedLens &&','if (!needsInstall && !managedBundled &&')
after_bytes=after.encode('utf8')
archived=out/'input-modules'/relative
archived.write_bytes(after_bytes)
patch=''.join(difflib.unified_diff(text.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='a/pi-apk/'+relative,tofile='b/pi-apk/'+relative))
patch_path=out/'package-manager-bundled-packages-v2.patch'
patch_path.write_text(patch,encoding='utf8',newline='')
commands=[]
for args in [['--check'],[]]:
    cmd=['git','-c','core.autocrlf=false','apply',*args,str(patch_path)]
    p=subprocess.run(cmd,cwd=engine.parent,capture_output=True)
    commands.append({'argv':cmd,'exit':p.returncode,'stdout':p.stdout.decode(errors='replace'),'stderr':p.stderr.decode(errors='replace')})
    assert p.returncode==0,commands[-1]
assert target.read_bytes()==after_bytes
report={'path':'pi-apk/'+relative,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after_bytes).hexdigest(),'patchSha256':hashlib.sha256(patch_path.read_bytes()).hexdigest(),'commands':commands,'scope':'Android explicit managed package root selection only; exact/range/unversioned policy with original customPath guard retained; no asset/npm/env changes'}
(out/'ROUTE-PATCH.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps(report))

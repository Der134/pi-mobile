from pathlib import Path

root = Path('C:/Users/12648/AppData/Local/Temp/pipocket-c2-deploy-7nouevqn/engine/pi-apk')
path = root/'dist/core/package-manager.js'
before = path.read_bytes()
needle = b'''                let installedPath = this.getNpmInstallPath(parsed, resolvedScope);\n                const needsInstall'''
assert before.count(needle)==1
replacement = '''                let installedPath = this.getNpmInstallPath(parsed, resolvedScope);
                const bundledLens = process.platform === "android" && parsed.name === "pi-lens"
                    ? getEnv().PIPOCKET_LENS_PACKAGE_ROOT : undefined;
                let managedLens = false;
                if (bundledLens && (parsed.version === "4.4.8" ||
                    (this.getInstalledNpmVersion(installedPath) === "4.4.8" &&
                        (!parsed.version || (parsed.range && satisfies("4.4.8", parsed.range)))))) {
                    const pathSelections = [
                        [this.settingsManager.getGlobalSettings().extensions ?? [], this.agentDir],
                        [this.settingsManager.getProjectSettings().extensions ?? [], join(this.cwd, CONFIG_DIR_NAME)],
                    ];
                    const customPath = pathSelections.some(([entries, base]) => entries.some((entry) => {
                        if (typeof entry !== "string") return false;
                        const target = this.resolvePathFromBase(entry.replace(/^[+!\u002d]/, ""), base);
                        const rel = relative(installedPath, target);
                        return rel === "" || (rel !== ".." && !rel.startsWith(`..${sep}`) && !isAbsolute(rel));
                    })) || RESOURCE_TYPES.some((type) => (filter?.[type] ?? []).some((entry) =>
                        isAbsolute(entry.replace(/^[+!\u002d]/, ""))));
                    if (!customPath) {
                        const bundled = JSON.parse(readFileSync(join(bundledLens, "package.json"), "utf-8"));
                        if (bundled.name !== "pi-lens" || bundled.version !== "4.4.8")
                            throw new Error("Invalid bundled pi-lens 4.4.8");
                        installedPath = bundledLens;
                        managedLens = true;
                    }
                }
                const needsInstall'''.encode()
after = before.replace(needle,replacement)
needle = b'''                if (!needsInstall &&\n                    resolvedScope === "temporary"'''
assert after.count(needle)==1
after=after.replace(needle,b'''                if (!needsInstall && !managedLens &&\n                    resolvedScope === "temporary"''')
path.write_bytes(after)
print('patched isolated package resolver')

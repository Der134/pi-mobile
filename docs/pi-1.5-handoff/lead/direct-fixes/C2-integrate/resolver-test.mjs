import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

const [engine, lens, output] = process.argv.slice(2);
const platform = process.platform;
const root = fs.mkdtempSync(path.join(os.tmpdir(), 'pipocket-lens-resolver-'));
const { SettingsManager } = await import(pathToFileURL(path.join(engine, 'dist/core/settings-manager.js')));
const { DefaultPackageManager } = await import(pathToFileURL(path.join(engine, 'dist/core/package-manager.js')));
const { DefaultResourceLoader } = await import(pathToFileURL(path.join(engine, 'dist/core/resource-loader.js')));
const rows = [];
const oldEnv = { ...process.env };
process.env.PI_OFFLINE = '1';
process.env.PI_LENS_DISABLE_TOOL_INSTALL = '1';
process.env.PIPOCKET_LENS_PACKAGE_ROOT = lens;
process.env.PIPOCKET_LENS_TOOLS_DIR = path.resolve(lens, '../../../tools');
process.env.PI_LENS_HOME = path.join(root, 'lens-state');

function write(file, data) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, data);
}
function install(base, name, version) {
  const target = path.join(base, 'node_modules', name);
  write(path.join(target, 'package.json'), JSON.stringify({ name, version, pi: { extensions: ['dist/index.js'] } }));
  write(path.join(target, 'dist/index.js'), 'export default function(pi) { pi.registerCommand("fixture-command", { description: "local fixture", handler: async () => {} }); }');
  return target;
}
async function run(name, options, check) {
  const here = path.join(root, name);
  const agent = path.join(here, 'agent');
  const cwd = path.join(here, 'project');
  fs.mkdirSync(agent, { recursive: true }); fs.mkdirSync(cwd, { recursive: true });
  const dummyNpm = path.join(here, 'empty-global.cjs');
  write(dummyNpm, `console.log(${JSON.stringify(path.join(here, 'global'))})`);
  const prior = options.installed ? install(path.join(agent, 'npm'), 'pi-lens', options.installed) : undefined;
  const custom = install(path.join(agent, 'custom'), 'pi-lens', '4.4.8');
  const other = install(path.join(agent, 'npm'), 'rpiv-todo', '2.15.0');
  if (options.projectInstalled) install(path.join(cwd, '.pi/npm'), 'pi-lens', options.projectInstalled);
  const extensionOverrides = options.oldPath ? [path.join(prior, 'dist/index.js'), `-${path.join(prior, 'dist/index.js')}`] : [];
  const packages = options.custom ? [custom] : options.absolutePackageFilter
    ? [{ source: 'npm:pi-lens', extensions: [path.join(prior, 'dist/index.js'), `!${path.join(prior, 'dist/index.js')}`] }]
    : options.packages;
  const globalSettings = { npmCommand: [process.execPath, dummyNpm], packages, extensions: extensionOverrides };
  const projectSettings = { packages: options.project ?? [] };
  const globalPath = path.join(agent, 'settings.json');
  const projectPath = path.join(cwd, '.pi/settings.json');
  write(globalPath, JSON.stringify(globalSettings)); write(projectPath, JSON.stringify(projectSettings));
  const globalBytes = fs.readFileSync(globalPath); const projectBytes = fs.readFileSync(projectPath);
  Object.defineProperty(process, 'platform', { value: options.platform ?? 'android' });
  const settingsManager = SettingsManager.create(cwd, agent, { projectTrusted: options.trusted ?? true });
  const manager = new DefaultPackageManager({ cwd, agentDir: agent, settingsManager });
  const result = await manager.resolve();
  await check(result, { cwd, agent, prior, custom, other, settingsManager, manager });
  assert.deepEqual(fs.readFileSync(globalPath), globalBytes, 'global settings bytes changed');
  assert.deepEqual(fs.readFileSync(projectPath), projectBytes, 'project settings bytes changed');
  rows.push({ name, passed: true, extensions: result.extensions.map(({ path, enabled, metadata }) => ({ path, enabled, scope: metadata.scope, source: metadata.source })) });
}
const enabledLens = result => result.extensions.filter(e => e.enabled && e.metadata.source.includes('pi-lens'));
const bundledIndex = path.join(lens, 'dist/index.js');
try {
  await run('installed-fixed', { packages: ['npm:pi-lens', 'npm:rpiv-todo@2.15.0'], installed: '4.4.8' }, (r, c) => {
    assert.equal(enabledLens(r)[0].path, bundledIndex);
    assert(r.extensions.some(e => e.path === path.join(c.other, 'dist/index.js')));
    assert.equal(c.manager.getInstalledPath('npm:pi-lens', 'user'), c.prior, 'install/remove path must stay user-owned');
  });
  await run('explicit-fixed-empty', { packages: ['npm:pi-lens@4.4.8'] }, r => assert.equal(enabledLens(r)[0].path, bundledIndex));
  await run('unfixed-empty', { packages: ['npm:pi-lens'] }, r => assert.equal(enabledLens(r).length, 0));
  await run('no-lens-selected', { packages: ['npm:rpiv-todo@2.15.0'] }, r => assert.equal(enabledLens(r).length, 0));
  await run('other-version', { packages: ['npm:pi-lens'], installed: '4.4.7' }, (r, c) => assert.equal(enabledLens(r)[0].path, path.join(c.prior, 'dist/index.js')));
  await run('other-pin', { packages: ['npm:pi-lens@4.4.7'], installed: '4.4.7' }, (r, c) => assert.equal(enabledLens(r)[0].path, path.join(c.prior, 'dist/index.js')));
  await run('desktop-unchanged', { packages: ['npm:pi-lens'], installed: '4.4.8', platform }, (r, c) => assert.equal(enabledLens(r)[0].path, path.join(c.prior, 'dist/index.js')));
  await run('custom-path', { custom: true }, (r, c) => assert.equal(r.extensions.find(e => e.enabled).path, path.join(c.custom, 'dist/index.js')));
  await run('relative-filter-disabled', { packages: [{ source: 'npm:pi-lens@4.4.8', extensions: [] }] }, r => assert.equal(enabledLens(r).length, 0));
  await run('autoload-disabled', { packages: [{ source: 'npm:pi-lens@4.4.8', autoload: false }] }, r => assert.equal(enabledLens(r).length, 0));
  await run('absolute-old-top-level-choice', { packages: ['npm:pi-lens'], installed: '4.4.8', oldPath: true }, (r, c) => {
    assert.equal(enabledLens(r)[0].path, path.join(c.prior, 'dist/index.js'));
    assert(!r.extensions.some(e => e.path === bundledIndex));
  });
  await run('absolute-package-filter-excludes', { installed: '4.4.8', absolutePackageFilter: true }, r => {
    assert.equal(enabledLens(r).length, 0);
    assert(!r.extensions.some(e => e.path === bundledIndex));
  });
  await run('project-other-version-wins', { packages: ['npm:pi-lens@4.4.8'], project: ['npm:pi-lens@4.4.7'], installed: '4.4.8', projectInstalled: '4.4.7' }, (r, c) => {
    assert.equal(enabledLens(r).length, 1);
    assert.equal(enabledLens(r)[0].path, path.join(c.cwd, '.pi/npm/node_modules/pi-lens/dist/index.js'));
    assert.equal(enabledLens(r)[0].metadata.scope, 'project');
  });
  await run('untrusted-project-ignored', { packages: [], project: ['npm:pi-lens@4.4.8'], trusted: false }, r => assert.equal(enabledLens(r).length, 0));
  await run('project-fixed-dedup-and-real-loader', { packages: ['npm:pi-lens@4.4.8'], project: ['npm:pi-lens@4.4.8'], projectInstalled: '4.4.8' }, async (r, c) => {
    assert.equal(enabledLens(r).length, 1);
    assert.equal(enabledLens(r)[0].metadata.scope, 'project');
    const loader = new DefaultResourceLoader({ cwd: c.cwd, agentDir: c.agent, settingsManager: c.settingsManager,
      additionalExtensionPaths: ['npm:pi-lens@4.4.8'], noSkills: true, noThemes: true, noPromptTemplates: true, noContextFiles: true });
    const pretrust = await loader.loadProjectTrustExtensions();
    assert.equal(pretrust.errors.length, 0, JSON.stringify(pretrust.errors));
    assert.equal(pretrust.extensions.length, 1);
    assert.equal(pretrust.extensions[0].tools.size, 13);
    await loader.reload();
    const actual = loader.getExtensions();
    assert.equal(actual.errors.length, 0, JSON.stringify(actual.errors));
    assert.equal(actual.extensions.length, 1, 'CLI/user/project same resource loaded twice');
    assert.equal(actual.extensions[0].tools.size, 13);
  });
  write(output, JSON.stringify({ platform: 'Windows host with Android process.platform override for resolver only; not Android runtime evidence', cases: rows }, null, 2));
  console.log(`FACT ${rows.length} real PackageManager / ResourceLoader cases passed; settings unchanged`);
} finally {
  Object.defineProperty(process, 'platform', { value: platform });
  for (const key of Object.keys(process.env)) if (!(key in oldEnv)) delete process.env[key];
  Object.assign(process.env, oldEnv);
  fs.rmSync(root, { recursive: true });
}

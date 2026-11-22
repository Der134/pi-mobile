const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { createRequire } = require('module');
const { pathToFileURL } = require('url');
const root = process.argv[2];
const lens = path.join(root, 'npm/node_modules/pi-lens/dist/index.js');
const req = createRequire(lens);
function inspect(name, p) {
  try {
    const stat = fs.statSync(p);
    console.log(JSON.stringify({stage: name, path: p, realpath: fs.realpathSync(p), mode: stat.mode.toString(8), size: stat.size, sha256: crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}));
  } catch (e) { console.log(JSON.stringify({stage: name, path: p, error: e.stack})); }
}
(async () => {
  console.log(JSON.stringify({stage:'environment', node:process.version, execPath:process.execPath, platform:process.platform, arch:process.arch, cwd:process.cwd()}));
  let entry, wasm;
  try { entry = req.resolve('web-tree-sitter'); console.log(JSON.stringify({stage:'resolve-module', entry})); }
  catch(e) { console.log(JSON.stringify({stage:'resolve-module', error:e.stack})); throw e; }
  try { wasm = req.resolve('web-tree-sitter/tree-sitter.wasm'); console.log(JSON.stringify({stage:'resolve-wasm', wasm})); }
  catch(e) { console.log(JSON.stringify({stage:'resolve-wasm', error:e.stack})); throw e; }
  const grammar = path.join(root, 'npm/node_modules/pi-lens/grammars/tree-sitter-typescript.wasm');
  inspect('module-file', entry); inspect('runtime-wasm', wasm); inspect('grammar-wasm', grammar);
  let mod;
  try { mod = await import(pathToFileURL(entry).href); console.log(JSON.stringify({stage:'evaluate-module', exports:Object.keys(mod)})); }
  catch(e) { console.log(JSON.stringify({stage:'evaluate-module', error:e.stack})); throw e; }
  const Parser = mod.Parser || mod.default || mod;
  try { await Parser.init({locateFile: n => path.join(path.dirname(wasm), n)}); console.log(JSON.stringify({stage:'parser-init', ok:true})); }
  catch(e) { console.log(JSON.stringify({stage:'parser-init', error:e.stack})); throw e; }
  try {
    const language = await mod.Language.load(grammar);
    const parser = new Parser(); parser.setLanguage(language);
    const tree = parser.parse('export function alpha(value: number): number { return value; }');
    console.log(JSON.stringify({stage:'grammar-and-parse', root:tree.rootNode.type, text:tree.rootNode.toString()}));
  } catch(e) { console.log(JSON.stringify({stage:'grammar-and-parse', error:e.stack})); throw e; }
})().catch(() => { process.exitCode = 1; });

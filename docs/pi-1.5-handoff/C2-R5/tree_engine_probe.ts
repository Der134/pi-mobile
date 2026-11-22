import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';

const root = '/data/data/com.pipocket.pipoc.debug/files/c2r5-probe';
const output = path.join(root, 'tree-engine-events.jsonl');
const log = (stage: string, data: any) => fs.appendFileSync(output, JSON.stringify({stage, ...data}) + '\n');
function inspect(stage: string, file: string) {
  try {
    const s = fs.statSync(file);
    log(stage, {file, realpath:fs.realpathSync(file), mode:s.mode.toString(8), bytes:s.size, sha256:crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')});
  } catch (e: any) { log(stage, {file, error:e.stack ?? String(e)}); }
}
export default function(pi: any) {
  pi.on('session_start', async (_event: any, ctx: any) => {
    log('environment', {node:process.version, execPath:process.execPath, platform:process.platform, arch:process.arch, cwd:ctx.cwd, trusted:ctx.isProjectTrusted()});
    const requireFromLens = createRequire(path.join(root, 'npm/node_modules/pi-lens/dist/index.js'));
    let entry: string, wasm: string;
    try { entry = requireFromLens.resolve('web-tree-sitter'); log('resolve-module', {entry}); }
    catch (e: any) { log('resolve-module', {error:e.stack ?? String(e)}); return; }
    try { wasm = requireFromLens.resolve('web-tree-sitter/tree-sitter.wasm'); log('resolve-wasm', {wasm}); }
    catch (e: any) { log('resolve-wasm', {error:e.stack ?? String(e)}); return; }
    const grammar = path.join(root, 'npm/node_modules/pi-lens/grammars/tree-sitter-typescript.wasm');
    inspect('module-file', entry); inspect('runtime-wasm', wasm); inspect('grammar-wasm', grammar);
    let mod: any;
    try { mod = await import(pathToFileURL(entry).href); log('evaluate-module', {exports:Object.keys(mod)}); }
    catch (e: any) { log('evaluate-module', {error:e.stack ?? String(e)}); return; }
    const Parser = mod.Parser || mod.default || mod;
    try { await Parser.init({locateFile:(name: string) => path.join(path.dirname(wasm), name)}); log('parser-init', {ok:true}); }
    catch (e: any) { log('parser-init', {error:e.stack ?? String(e)}); return; }
    try {
      const language = await mod.Language.load(grammar);
      const parser = new Parser(); parser.setLanguage(language);
      const tree = parser.parse('export function alpha(value: number): number { return value; }');
      log('grammar-and-parse', {root:tree.rootNode.type, text:tree.rootNode.toString()});
    } catch (e: any) { log('grammar-and-parse', {error:e.stack ?? String(e)}); }
  });
}

// Capability probe only: this does not claim pi-lens AST-grep compatibility.
import {createRequire} from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
const root=process.env.W4_ROOT;
const npm=process.env.C2_NPM || path.join(root,'agent/npm');
const require=createRequire(path.join(npm,'package.json'));
const ts=require('web-tree-sitter');
const grammar=path.join(npm,'node_modules/pi-lens/grammars/tree-sitter-typescript.wasm');
const wasm=require.resolve('web-tree-sitter/tree-sitter.wasm');
await ts.Parser.init({locateFile:()=>wasm});
const language=await ts.Language.load(grammar);
const parser=new ts.Parser(); parser.setLanguage(language);
const source=fs.readFileSync(path.join(root,'cwd/sample.ts'),'utf8');
const tree=parser.parse(source);
const symbols=[];
for(const n of tree.rootNode.namedChildren){if(n.type==='export_statement'){symbols.push(n.toString());}}
const result={runtime:process.version,platform:process.platform,arch:process.arch,grammar,wasm,root:tree.rootNode.type,hasError:tree.rootNode.hasError,symbols};
fs.writeFileSync(path.join(root,'logs/wasm-probe.json'),JSON.stringify(result,null,2));
tree.delete(); parser.delete();
console.log(JSON.stringify(result));

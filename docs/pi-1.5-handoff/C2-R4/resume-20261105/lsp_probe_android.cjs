// Offline protocol probe. Supply verified package roots and a new isolated output directory.
const fs = require('node:fs');
const path = require('node:path');
const cp = require('node:child_process');
const { pathToFileURL, fileURLToPath } = require('node:url');
const [serverRoot, tsRoot, output] = process.argv.slice(2);
if (!serverRoot || !tsRoot || !output) throw Error('Usage: node lsp_probe.cjs <typescript-language-server root> <typescript root> <new output directory>');
const serverPkg = require(path.resolve(serverRoot, 'package.json'));
const tsPkg = require(path.resolve(tsRoot, 'package.json'));
if (serverPkg.version !== '5.3.0' || tsPkg.version !== '5.9.3') throw Error('Version mismatch');
const bin = typeof serverPkg.bin === 'string' ? serverPkg.bin : serverPkg.bin['typescript-language-server'];
const server = path.resolve(serverRoot, bin);
const tsserver = path.resolve(tsRoot, 'lib/tsserver.js');
fs.mkdirSync(output, { recursive: false });
const work = path.resolve(output, 'workspace'); fs.mkdirSync(work);
const home = path.resolve(output, 'home'); fs.mkdirSync(home);
const file = path.join(work, 'sample.ts');
const source = 'export function alpha(value: number): number { return value; }\nconst answer: string = 42;\nconst first = alpha(1);\nconst second = alpha(2);\n';
fs.writeFileSync(file, source);
const trace = fs.createWriteStream(path.resolve(output, 'protocol.jsonl'));
const stderr = fs.createWriteStream(path.resolve(output, 'server.stderr'));
const uri = pathToFileURL(file).href;
const rootUri = pathToFileURL(work).href;
function sameDocument(value) {
  const actual = path.resolve(fileURLToPath(value));
  return process.platform === 'win32' ? actual.toLowerCase() === file.toLowerCase() : actual === file;
}
const env = { LD_LIBRARY_PATH: process.env.LD_LIBRARY_PATH || '', PATH: process.env.PATH || '', SystemRoot: process.env.SystemRoot || '', TEMP: home, TMP: home, HOME: home, USERPROFILE: home, TSSERVER_PATH: tsserver };
const child = cp.spawn(process.execPath, [server, '--stdio'], { cwd: work, env, stdio: ['pipe','pipe','pipe'] });
child.stderr.pipe(stderr);
let buffer = Buffer.alloc(0), finished = false, diagnostics = null;
const replies = new Map();
function send(obj) { const body=Buffer.from(JSON.stringify(obj)); trace.write(JSON.stringify({direction:'client',message:obj})+'\n'); child.stdin.write(`Content-Length: ${body.length}\r\n\r\n`); child.stdin.write(body); }
function request(id,method,params) { send({jsonrpc:'2.0',id,method,params}); }
function end(reason) {
  if (finished) return; finished=true;
  const def=replies.get(2), refs=replies.get(3);
  const locs=x => Array.isArray(x) ? x : x ? [x] : [];
  const definition=locs(def?.result).some(x => sameDocument(x.uri || x.targetUri) && (x.range || x.targetSelectionRange)?.start?.line === 0);
  const references=locs(refs?.result).filter(x => sameDocument(x.uri)).length;
  const error=diagnostics && sameDocument(diagnostics.uri) && diagnostics.diagnostics.some(x => String(x.code)==='2322' && x.range.start.line===1);
  const result={reason, serverVersion:serverPkg.version,typescriptVersion:tsPkg.version,server,tsserver,workspace:work,definition,references,ts2322:!!error};
  fs.writeFileSync(path.resolve(output,'result.json'),JSON.stringify(result,null,2));
  if (!child.killed) child.kill(); trace.end(); stderr.end();
  process.exitCode=reason === 'complete' && definition && references>=2 && error ? 0 : 1;
}
child.on('error',e=>end('spawn error: '+e.message));
child.on('exit',(code,signal)=>end(`server exit ${code} ${signal}`));
child.stdout.on('data', chunk => {
  buffer=Buffer.concat([buffer,chunk]);
  while (true) {
    const i=buffer.indexOf('\r\n\r\n'); if(i<0) return;
    const match=/content-length:\s*(\d+)/i.exec(buffer.subarray(0,i).toString());
    if(!match) return end('malformed header');
    const size=Number(match[1]); if(buffer.length<i+4+size) return;
    let msg; try { msg=JSON.parse(buffer.subarray(i+4,i+4+size)); } catch { return end('invalid JSON'); }
    buffer=buffer.subarray(i+4+size); trace.write(JSON.stringify({direction:'server',message:msg})+'\n');
    if (msg.id===1) {
      if(msg.error) return end('initialize error');
      send({jsonrpc:'2.0',method:'initialized',params:{}});
      send({jsonrpc:'2.0',method:'textDocument/didOpen',params:{textDocument:{uri,languageId:'typescript',version:1,text:source}}});
      request(2,'textDocument/definition',{textDocument:{uri},position:{line:2,character:15}});
      request(3,'textDocument/references',{textDocument:{uri},position:{line:0,character:17},context:{includeDeclaration:true}});
    } else if (msg.method==='textDocument/publishDiagnostics' && sameDocument(msg.params.uri)) diagnostics=msg.params;
    else if (msg.id===2 || msg.id===3) replies.set(msg.id,msg);
    else if (msg.id !== undefined && msg.method) send({jsonrpc:'2.0',id:msg.id,result:null});
    if(replies.has(2) && replies.has(3) && diagnostics?.diagnostics.some(x=>String(x.code)==='2322')) end('complete');
  }
});
request(1,'initialize',{processId:process.pid,rootUri,initializationOptions:{tsserver:{path:tsserver}},capabilities:{textDocument:{publishDiagnostics:{}}},workspaceFolders:[{uri:rootUri,name:'probe'}]});
setTimeout(()=>end('timeout'),30000).unref();
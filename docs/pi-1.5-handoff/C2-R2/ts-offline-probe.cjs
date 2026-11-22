// Isolated host-side compiler probe; this is NOT an LSP or Android test.
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const tsRoot = process.env.C2_TYPESCRIPT_ROOT;
if (!tsRoot) throw new Error('Set C2_TYPESCRIPT_ROOT to the audited TypeScript 5.9.3 package');
const ts = require(path.join(tsRoot, 'lib', 'typescript.js'));
if (ts.version !== '5.9.3') throw new Error(`Unexpected TypeScript ${ts.version}`);
const source = 'export function alpha(value: number): number { return value + 1; }\nconst result: string = alpha(2);\n';
const file = ts.normalizePath(path.resolve('probe.ts'));
const options = { noLib: true, noResolve: true, strict: true, target: ts.ScriptTarget.ES2022 };
const host = {
  getScriptFileNames: () => [file], getScriptVersion: () => '0',
  getScriptSnapshot: n => n === file ? ts.ScriptSnapshot.fromString(source) : undefined,
  getCurrentDirectory: () => path.dirname(file), getCompilationSettings: () => options,
  getDefaultLibFileName: () => '', fileExists: n => n === file,
  readFile: n => n === file ? source : undefined, readDirectory: () => [],
};
const service = ts.createLanguageService(host);
const diagnostics = service.getSemanticDiagnostics(file).map(d => ({code:d.code, start:d.start, message:ts.flattenDiagnosticMessageText(d.messageText, '\n')}));
const position = source.lastIndexOf('alpha');
const definitions = (service.getDefinitionAtPosition(file, position) || []).map(d => ({fileName:d.fileName, start:d.textSpan.start, length:d.textSpan.length, name:d.name}));
const payload = {typescriptVersion:ts.version, typescriptJsSha256:crypto.createHash('sha256').update(fs.readFileSync(path.join(tsRoot,'lib','typescript.js'))).digest('hex'), source, diagnostics, referenceOffset:position, definitions};
console.log(JSON.stringify(payload, null, 2));
if (!diagnostics.some(d => d.code === 2322) || !definitions.some(d => d.name === 'alpha' && d.start === source.indexOf('alpha'))) process.exitCode = 1;

import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const [engine,output]=process.argv.slice(2);
const file=path.join(engine,'dist/core/package-manager.js');
const source=fs.readFileSync(file,'utf8');
const require=createRequire(pathToFileURL(path.join(engine,'package.json')));
const {valid,satisfies}=require('semver');
const {DefaultPackageManager}=await import(pathToFileURL(file));
const selectionBody=source.slice(source.indexOf('                    const bundledVersionMatches = '),source.indexOf('                        const pathSelections = '));
assert(selectionBody.endsWith('if (bundled.name === parsed.name && bundledVersionMatches && !preserveInstalledVersion) {\n'));
const declarations=selectionBody.slice(0,selectionBody.indexOf('                    if (bundled.name'));
const condition=selectionBody.split('if (')[1].split(') {')[0];
const selection=new Function('parsed','bundled','installedVersion','valid','satisfies',declarations+'return Boolean('+condition+');');
const manager=new DefaultPackageManager({cwd:path.resolve('probe-cwd'),agentDir:path.resolve('probe-agent'),settingsManager:{getGlobalSettings:()=>({}),getProjectSettings:()=>({})}});
const versionCases=[
 ['exact same, missing install','1.2.3',undefined,'1.2.3',true],
 ['exact same, different installed version','1.2.3','0.9.0','1.2.3',true],
 ['exact older than fixed bundle','1.2.2',undefined,'1.2.3',false],
 ['exact newer than fixed bundle','2.0.0','2.0.0','1.2.3',false],
 ['range matching, missing install','^1.0.0',undefined,'1.2.3',true],
 ['range matching, installed same','^1.0.0','1.2.3','1.2.3',true],
 ['range matching, different installed satisfies','^1.0.0','1.1.0','1.2.3',false],
 ['range matching, different installed outside range','^1.0.0','0.9.0','1.2.3',true],
 ['range excludes bundle','^2.0.0',undefined,'1.2.3',false],
 ['range excludes bundle despite install outside range','^2.0.0','0.9.0','1.2.3',false],
 ['unversioned, missing install',undefined,undefined,'1.2.3',true],
 ['unversioned, installed same',undefined,'1.2.3','1.2.3',true],
 ['unversioned, installed different',undefined,'1.1.0','1.2.3',false],
 ['tag does not declare a matching version','latest',undefined,'1.2.3',false],
 ['invalid bundle version','^1.0.0',undefined,'invalid',false],
 ['prerelease exact','1.2.3-beta.1',undefined,'1.2.3-beta.1',true],
 ['prerelease outside stable range','^1.0.0',undefined,'1.2.3-beta.1',false],
];
const results=versionCases.map(([name,configured,installed,bundledVersion,expected])=>{
 const parsed=manager.parseSource('npm:probe'+(configured?'@'+configured:''));
 const actual=selection(parsed,{name:'probe',version:bundledVersion},installed,valid,satisfies);
 assert.equal(actual,expected,name);return {name,configured,installed,bundledVersion,expected,actual};
});
const wrongName=selection(manager.parseSource('npm:probe@1.2.3'),{name:'other',version:'1.2.3'},undefined,valid,satisfies);
assert.equal(wrongName,false);results.push({name:'actual manifest name must match selected source',expected:false,actual:wrongName});
const guardBody=source.slice(source.indexOf('                        const pathSelections = '),source.indexOf('                        if (!customPath) {'));
const guard=new Function('installedPath','filter','CONFIG_DIR_NAME','RESOURCE_TYPES','join','relative','sep','isAbsolute',guardBody+'return customPath;');
const agent=path.resolve('probe-agent'),cwd=path.resolve('probe-cwd'),installed=path.join(agent,'npm/node_modules/probe');
const guardCases=[
 ['global absolute path into original install',[path.join(installed,'index.ts')],[],undefined,true],
 ['global relative path into original install',['npm/node_modules/probe/index.ts'],[],undefined,true],
 ['global prefixed disabled original path',['-'+path.join(installed,'index.ts')],[],undefined,true],
 ['project absolute path into original install',[],[path.join(installed,'index.ts')],undefined,true],
 ['absolute extension filter',[],[],{extensions:[path.join(installed,'index.ts')]},true],
 ['absolute skills filter',[],[],{skills:[path.join(installed,'SKILL.md')]},true],
 ['relative filter stays relative',[],[],{extensions:['index.ts']},false],
 ['unrelated explicit extension',[path.resolve('other/index.ts')],[],undefined,false],
 ['no explicit selections',[],[],undefined,false],
];
for(const [name,globalExtensions,projectExtensions,filter,expected] of guardCases){
 const context=new DefaultPackageManager({cwd,agentDir:agent,settingsManager:{getGlobalSettings:()=>({extensions:globalExtensions}),getProjectSettings:()=>({extensions:projectExtensions})}});
 const actual=guard.call(context,installed,filter,'.pi',['extensions','skills','prompts','themes'],path.join,path.relative,path.sep,path.isAbsolute);
 assert.equal(actual,expected,name);results.push({name,expected,actual});
}
const report={scope:'Local pure decision contract extracted from actual unbundled implementation; real parseSource/semver/path methods; no fake process.platform, no claim of Android branch execution',platform:process.platform,sourceSha256:createHash('sha256').update(source).digest('hex'),selectionSource:declarations+condition,guardSource:guardBody,cases:results,allPass:true,androidRouteRuntime:'UNKNOWN; requires actual Android main CLI'};
fs.writeFileSync(output,JSON.stringify(report,null,2));
console.log(JSON.stringify({allPass:true,cases:results.length,platform:process.platform,scope:report.scope}));

import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]),out=path.resolve(process.argv[3]);
const runtime=process.argv[4]?path.resolve(process.argv[4]):path.join(root,'src');
const extension=process.argv[4]?'js':'ts';
const {compile}=await import(pathToFileURL(path.join(runtime,`index.${extension}`)));
const {formats}=await import(pathToFileURL(path.join(runtime,`formats/index.${extension}`)));
const {suiteFiles,suiteSchemas}=await import(pathToFileURL(path.join(root,'test/suite.ts')));
const schemas=suiteSchemas(),failures=[],disagreements=[],watched=[];
const wanted=new Set(JSON.parse(fs.readFileSync(new URL('./baseline-suite.json',import.meta.url),'utf8')).failures.map(x=>x.name));
let cases=0;
for(const file of suiteFiles())for(const group of file.groups)for(const test of group.tests){
 const fileName=file.name.replaceAll('\\','/');
 const name=[fileName,group.description,test.description].join(' > ');
 try {
  const validator=compile(group.schema,{draft:file.draft,schemas,formats:fileName.includes('/optional/format/')?formats:undefined});
  const actual=validator.check(test.data),errors=validator.errors(test.data);
  if(wanted.has(name))watched.push({name,expected:test.valid,actual,errors});
  if(actual!==test.valid)failures.push({name,expected:test.valid,actual,errors});
  if((errors.length===0)!==actual)disagreements.push({name,actual,errors});
 }catch(error){failures.push({name,error:String(error),stack:error.stack});}
 cases++;
}
const result={cases,assertions:cases*2,runtime,failures,disagreements,watched};
fs.writeFileSync(out,JSON.stringify(result,null,2));
console.log(JSON.stringify({cases,failures:failures.length,disagreements:disagreements.length}));
process.exitCode=failures.length||disagreements.length?1:0;

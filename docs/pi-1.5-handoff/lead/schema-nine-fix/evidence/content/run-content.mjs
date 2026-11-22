import fs from 'node:fs';
import assert from 'node:assert/strict';
import {compile} from './src/index.ts';
import {formats} from './src/formats/index.ts';
import {suiteFiles,suiteSchemas} from './test/suite.ts';
const schemas=suiteSchemas(), results=[], mismatches=[], agreement=[];
for(const file of suiteFiles())for(const group of file.groups)for(const item of group.tests){
 const filename=file.name.replaceAll('\\','/'),name=[filename,group.description,item.description].join(' > '),v=compile(group.schema,{draft:file.draft,schemas,formats:filename.includes('/optional/format/')?formats:undefined});
 const actual=v.check(item.data),errors=v.errors(item.data);
 if((errors.length===0)!==actual)agreement.push({name,actual,errors});
 if(actual!==item.valid)mismatches.push({name,expected:item.valid,actual});
 if(filename.endsWith('/content'))results.push({name,expected:item.valid,actual,errors});
}
const result={total:suiteFiles().reduce((n,f)=>n+f.groups.reduce((m,g)=>m+g.tests.length,0),0),content:results,mismatches,agreement};
fs.writeFileSync(process.argv[2],JSON.stringify(result,null,2));
console.log(JSON.stringify({total:result.total,contentCases:results.length,contentMismatches:results.filter(x=>x.actual!==x.expected).length,allMismatches:mismatches.length,agreementFailures:agreement.length}));
assert.equal(agreement.length,0);

const j=require('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/runtime-fixtures/pi-tree/pi-apk/node_modules/jiti/lib/jiti.cjs');
console.log('exports',Object.keys(j));
const f=j.createJiti(__filename,{fsCache:false,moduleCache:false});
console.log('instance',Object.keys(f),'transform',typeof f.transform);
console.log('transform signature',f.transform.toString().slice(0,1800));

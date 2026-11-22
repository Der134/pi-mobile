import fs from 'node:fs';
const modules=['@earendil-works/pi-agent-core','@earendil-works/pi-ai','@earendil-works/pi-ai/compat','@earendil-works/pi-schema','@earendil-works/pi-schema/formats','@earendil-works/pi-codemode','@earendil-works/pi-mcp','jiti','jiti/static','typebox','quickjs-wasi','@silvia-odwyer/photon-node'];
for(const name of modules){const mod=await import(name);console.log(JSON.stringify({module:name,path:import.meta.resolve(name),exports:Object.keys(mod).length}));}
for(const name of ['quickjs-wasi/quickjs.wasm','quickjs-wasi/url.so','quickjs-wasi/crypto.so']){
const url=new URL(import.meta.resolve(name));const data=fs.readFileSync(url);if(data.subarray(0,4).toString('hex')!=='0061736d')throw Error('not WASM '+name);console.log(JSON.stringify({wasm:name,bytes:data.length}));}

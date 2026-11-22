import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';import assert from 'node:assert/strict';
const root=process.env.C1_ROOT,out=path.join(root,'delivery','oauth');fs.mkdirSync(out,{recursive:true});
const load=p=>import(pathToFileURL(path.join(root,'engine150/pi-apk',p)));const save=(n,x)=>fs.writeFileSync(path.join(out,n+'.json'),JSON.stringify(x,null,2));
const {signInMcpServer}=await load('dist/extensions/mcp/oauth.js');const {MemoryOAuthStateStore}=await load('node_modules/@earendil-works/pi-mcp/dist/oauth/index.js');
const issuer='https://c1-oauth.invalid',serverUrl=issuer+'/mcp';let current;
globalThis.fetch=async(input,init={})=>{
 const url=String(input);assert(url.startsWith(issuer+'/'),'unexpected transport '+url);let response,status=200;
 if(url.includes('resource'))response={resource:serverUrl,authorization_servers:[issuer]};
 else if(url.includes('metadata')||url.includes('well-known'))response={issuer,authorization_endpoint:issuer+'/authorize',token_endpoint:issuer+'/token',registration_endpoint:issuer+'/register',response_types_supported:['code'],grant_types_supported:['authorization_code'],code_challenge_methods_supported:['S256'],token_endpoint_auth_methods_supported:['none'],client_id_metadata_document_supported:true,authorization_response_iss_parameter_supported:true};
 else if(url.endsWith('/register')){const body=JSON.parse(init.body);response={...body,client_id:'c1-registered',client_id_issued_at:1};}
 else if(url.endsWith('/token'))response={access_token:'C1-FAKE-ACCESS',token_type:'Bearer',expires_in:3600};
 else throw new Error('Unexpected local fixture URL '+url);
 current.calls.push({url,method:init.method??'GET',body:init.body,response,status});return new Response(JSON.stringify(response),{status,headers:{'content-type':'application/json'}});
};
async function probe(name,settings,store=new MemoryOAuthStateStore(),badState=false){
 current={name,settings,calls:[],authorizationUrl:null};let authorizationUrl;
 try{await signInMcpServer({serverUrl,store,settings:{authServerMetadataUrl:issuer+'/metadata',...settings},signal:AbortSignal.timeout(5000),prompt:{showAuthorizationUrl(url){authorizationUrl=new URL(url);current.authorizationUrl=url.href;},async promptForRedirectUrl(){const url=new URL(authorizationUrl.searchParams.get('redirect_uri'));url.searchParams.set('code','C1-FAKE-CODE');url.searchParams.set('state',badState?'WRONG':authorizationUrl.searchParams.get('state'));url.searchParams.set('iss',issuer);return url.href;}}});current.outcome='authorized-local-fixture';}catch(e){current.outcome='error';current.error=String(e);}
 current.saved=await store.load();save(name,current);console.log(name,current.outcome,current.calls.map(c=>c.url));return current;
}
const auto=await probe('auto-cimd',{});assert.equal(auto.outcome,'authorized-local-fixture');assert(!auto.calls.some(x=>x.url.endsWith('/register')));assert.equal(new URL(auto.authorizationUrl).searchParams.get('client_id'),'https://pi.dev/oauth/client.json');
const store=new MemoryOAuthStateStore();const dcr=await probe('dcr',{clientRegistration:'dcr'},store);assert.equal(dcr.calls.filter(x=>x.url.endsWith('/register')).length,1);
const reuse=await probe('reuse-old-client',{clientRegistration:'auto'},store);assert(!reuse.calls.some(x=>x.url.endsWith('/register')));assert.equal(new URL(reuse.authorizationUrl).searchParams.get('client_id'),'c1-registered');
const named=await probe('auto-custom-name',{clientName:'C1 custom'});assert.equal(named.calls.filter(x=>x.url.endsWith('/register')).length,1);
for(const url of ['file:///C:/must-not-read','custom://not-http']){const r=await probe('reject-'+url.split(':')[0],{authServerMetadataUrl:url});assert.equal(r.outcome,'error');assert.equal(r.calls.length,0);}
const bad=await probe('wrong-state',{},new MemoryOAuthStateStore(),true);assert.equal(bad.outcome,'error');assert(!bad.calls.some(x=>x.url.endsWith('/token')));
save('boundary',{realAuthorization:false,requiredExternalMaterials:['Authorized real MCP service URL and metadata','A consenting test account and browser login','Real callback approval and token-to-protected-tool round trip'],transport:'SDK sends intercepted in process; no DNS or real provider requests'});

import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {beginSession} from './w4-rpc.mjs';
const root = process.env.W4_ROOT;
const session = beginSession();
try {
  const commands = await session.request({type:'get_commands'},60000);
  assert(commands.success);
  const response = await session.request({type:'prompt',message:'/powerline placement above'},10000);
  fs.writeFileSync(path.join(root,'logs/extension-after.json'),JSON.stringify({response,settings:JSON.parse(fs.readFileSync(path.join(root,'agent/settings.json'),'utf8'))},null,2));
} finally { await session.finish(path.join(root,'logs/extension-raw.json'),{killAfterMs:2000}); }

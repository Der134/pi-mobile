import {createFixtureServer} from '../work/fixtures/faux-server-r1.mjs';
import fs from 'node:fs';
import path from 'node:path';

const logDir = process.argv[2];
fs.rmSync(logDir, {recursive: true, force: true});
const server = createFixtureServer(logDir);
await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const port = server.address().port;

async function post(mode, followup) {
  const messages = [{role: 'system', content: 'fixture'},
                    {role: 'user', content: 'C1R2 ' + mode}];
  if (followup) {
    messages.push({role: 'assistant', content: [{type: 'toolCall', id: 'x-1', name: 'c1_multi', arguments: {}}]});
    messages.push({role: 'tool', tool_call_id: 'x-1', content: 'tool result'});
  }
  const response = await fetch('http://127.0.0.1:' + port + '/v1/chat/completions', {
    method: 'POST', headers: {'content-type': 'application/json'},
    body: JSON.stringify({model: 'c1-r2', messages}),
  });
  const text = await response.text();
  return {status: response.status, bytes: Buffer.byteLength(text)};
}

const interruptFirst = await post('interrupt', false);
const successFirst = await post('success', false);
const successFollowup = await post('success', true);
server.close();
await new Promise((resolve) => setTimeout(resolve, 100));

const rows = fs.readFileSync(path.join(logDir, 'requests.jsonl'), 'utf8')
  .trim().split('\n').filter(Boolean).map((line) => JSON.parse(line));
const forbidden = ['body', 'request', 'response', 'messages', 'content', 'authorization', 'apiKey'];
const bodyLeaks = rows.flatMap((row) => forbidden.filter((key) => key in row));
const interrupt = rows.find((row) => row.mode === 'interrupt');
const success = rows.find((row) => row.mode === 'success' && row.followup === false);

const checks = {
  'three-rows-logged': rows.length === 3,
  'interrupt-deliberateDisconnect': interrupt && interrupt.deliberateDisconnect === true,
  'interrupt-responseEndsDone-false': interrupt && interrupt.responseEndsDone === false,
  'interrupt-responseTruncated': interrupt && interrupt.responseTruncated === true,
  'success-deliberateDisconnect-false': success && success.deliberateDisconnect === false,
  'success-responseEndsDone-true': success && success.responseEndsDone === true,
  'positive-responseBytes': rows.every((row) => Number.isInteger(row.responseBytes) && row.responseBytes > 0),
  'sha256-shape': rows.every((row) => typeof row.responseSha256 === 'string' && /^[0-9a-f]{64}$/.test(row.responseSha256)),
  'no-request-or-response-bodies': bodyLeaks.length === 0,
  'no-credentials': !rows.some((row) => JSON.stringify(row).match(/sk-|Bearer|TOKEN|SECRET/i)),
};
console.log(JSON.stringify({
  classification: 'FACT: real invocation of the derived controlled faux server on loopback; fixture metadata only',
  port, responses: {interruptFirst, successFirst, successFollowup},
  rows: rows.map((row) => Object.fromEntries(Object.entries(row).filter(([key]) => key !== 'url'))),
  checks, allPassed: Object.values(checks).every(Boolean),
}, null, 1));
process.exit(Object.values(checks).every(Boolean) ? 0 : 1);

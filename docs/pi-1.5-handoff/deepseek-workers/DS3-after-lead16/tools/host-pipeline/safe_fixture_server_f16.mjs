import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {pathToFileURL} from 'node:url';
// DS3-after-lead16: wrap the sealed C3-R4 fixture response generator.
// Only the request log destination is intercepted; the response generator is
// imported unmodified. Each request body and SSE response is archived as the
// original fixture payload; hashes are recorded so replay can be checked.
const [original, logDir, report] = process.argv.slice(2);
if (!original || !logDir || !report) throw new Error('usage: server <fixture> <logDir> <report>');
const append = fs.appendFileSync;
const target = path.resolve(logDir, 'requests.jsonl');
const requests = [];
const sha = (data) => crypto.createHash('sha256').update(data).digest('hex');
fs.mkdirSync(logDir, {recursive: true});
fs.appendFileSync = function (file, data, ...rest) {
  if (path.resolve(String(file)) !== target) return append.call(fs, file, data, ...rest);
  const row = JSON.parse(String(data));
  const serial = row.serial;
  const requestBytes = Buffer.byteLength(JSON.stringify(row.body));
  const responseBytes = Buffer.byteLength(row.response);
  const reqFile = 'serial-' + serial + '-request.json';
  const resFile = 'serial-' + serial + '-response.sse';
  const requestText = JSON.stringify(row.body, null, 2);
  fs.writeFileSync(path.join(logDir, reqFile), requestText);
  fs.writeFileSync(path.join(logDir, resFile), row.response);
  requests.push({
    serial, mode: row.mode, followup: row.followup,
    c1ToolDeclared: (row.body.tools ?? []).some(tool => tool?.function?.name === 'c1_multi'),
    requestBytes, responseBytes,
    requestSha256: sha(requestText), responseSha256: sha(row.response),
    responseSseFrames: (row.response.match(/^data: /gm) ?? []).length,
    responseEndsDone: row.response.includes('data: [DONE]'),
    hasToolCallsFinish: row.response.includes('"finish_reason":"tool_calls"'),
    hasStopFinish: row.response.includes('"finish_reason":"stop"'),
    deliberateDisconnect: row.deliberateDisconnect === true,
    requestFile: reqFile, responseFile: resFile,
  });
};
const {createFixtureServer} = await import(pathToFileURL(original).href);
const server = createFixtureServer(logDir);
server.listen(0, '127.0.0.1', () => console.log(JSON.stringify({ready: true, port: server.address().port})));
process.stdin.setEncoding('utf8');
process.stdin.on('data', chunk => {
  if (chunk.trim() !== 'stop') return;
  server.close(() => {
    fs.writeFileSync(report, JSON.stringify({
      scope: 'sealed C3-R4 fixture response generator; request/response original fixture payload archived; no real provider or user data',
      requests,
    }, null, 2));
    process.exit(0);
  });
});

import fs from 'node:fs';
import { createFauxCore, fauxAssistantMessage, fauxToolCall } from '@earendil-works/pi-ai';

// Initialize once per process. before_agent_start also fires after tool results,
// so resetting here would replay a delegation within the same request.
export default function (pi: any) {
  const child = !!(process.env.PI_SUBAGENT_CHILD || process.env.PI_SUBAGENT_RUNNER_PID);
  const trace = {pid:process.pid, ppid:process.ppid, uid:process.getuid?.(), cwd:process.cwd(),
    node:process.version, path:process.env.PATH, tmpdir:process.env.TMPDIR,
    subagentsTemp:process.env.PI_SUBAGENTS_TEMP_ROOT, child,
    runnerPid:process.env.PI_SUBAGENT_RUNNER_PID ?? null};
  fs.appendFileSync(process.env.HOME + '/probe-c3-faux-processes.jsonl', JSON.stringify(trace)+'\n');

  let script: any[] = [];
  if (child) script = [{text:process.env.W4_PROBE_STOP ? 'waiting '.repeat(150) : 'W4-CHILD-OK'}];
  else {
    const path = process.env.W4_FAUX_SCRIPT_FILE;
    if (!path) throw new Error('W4_FAUX_SCRIPT_FILE required');
    const value = JSON.parse(fs.readFileSync(path, 'utf8'));
    if (!Array.isArray(value)) throw new Error('faux script must be an array');
    script = value;
  }
  const faux = createFauxCore({provider:'w4faux', api:'w4faux', models:[{id:'w4-model', name:'W4 Faux'}], tokensPerSecond:process.env.W4_PROBE_STOP && child ? 2 : 100000});
  faux.setResponses(script.map((step: any) => step.toolCall
    ? fauxAssistantMessage([fauxToolCall(step.toolCall.name, step.toolCall.arguments)], {stopReason:'toolUse'})
    : fauxAssistantMessage(step.text ?? 'done')));
  pi.registerProvider('w4faux', {name:'W4 Faux', baseUrl:'http://127.0.0.1:0', apiKey:'w4-dummy', api:faux.api,
    models:faux.models.map((m: any) => ({id:m.id, name:m.name, api:faux.api, reasoning:false, input:['text'], cost:m.cost, contextWindow:m.contextWindow, maxTokens:m.maxTokens})),
    streamSimple:faux.streamSimple});
}

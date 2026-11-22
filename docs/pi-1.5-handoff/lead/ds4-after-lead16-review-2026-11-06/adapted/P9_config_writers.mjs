// P9 (DS4-after-lead16): config writers/consumers — real cross-process interleave
// on mcp.json using the ACTUAL engine writer (dist/extensions/mcp/config.js) and
// the ACTUAL App lock-transaction helper program extracted from settings_file_lock.dart.
// Negative control: two plain read-modify-write processes without the lock (lost update).
import fs from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { pathToFileURL } from "node:url";

const T = "C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-ds4-lead-review-20261106-w87iz23t";
const ROOT = path.join(T, "root");
const CLI = path.join(ROOT, "runtime", "pi-apk", "dist", "bundle", "cli.js");
const CONFIG_JS = path.join(ROOT, "runtime", "pi-apk", "dist", "extensions", "mcp", "config.js");
const LOCK_DART = path.join(T, "src", "app", "lib", "settings_file_lock.dart");
const NODE = process.execPath;
const CASE = path.join(ROOT, "configcase");
const OUT = "F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\lead\\ds4-after-lead16-review-2026-11-06\\checks";
fs.mkdirSync(OUT, { recursive: true });

const sha = (p) => createHash("sha256").update(fs.readFileSync(p)).digest("hex");

// 1) extract the real App helper program from settings_file_lock.dart
const dart = fs.readFileSync(LOCK_DART, "utf8");
const start = dart.indexOf('const String settingsLockProgram = r"""');
if (start < 0) throw new Error("settingsLockProgram anchor missing");
const bodyStart = start + 'const String settingsLockProgram = r"""'.length;
const end = dart.indexOf('""";', bodyStart);
if (end < 0) throw new Error("settingsLockProgram terminator missing");
const helperProgram = dart.slice(bodyStart, end);
const helperPath = path.join(T, "tools", "app-settings-lock-helper.cjs");
fs.writeFileSync(helperPath, helperProgram);

const caseDir = path.join(CASE, "mcp");
fs.mkdirSync(caseDir, { recursive: true });
const mcpPath = path.join(caseDir, "mcp.json");
fs.writeFileSync(mcpPath, JSON.stringify({ mcpServers: { base: { command: "node", args: ["-e", "//base"] } } }, null, 2) + "\n");

function appLockedWrite(file, change) {
  return new Promise((resolve, reject) => {
    const child = spawn(NODE, ["-e", helperProgram, CLI, file], { stdio: ["pipe", "pipe", "pipe"] });
    let buf = "";
    const events = [];
    let stderr = "";
    let settled = false;
    const finish = (err) => {
      if (settled) return;
      settled = true;
      const rec = { events: events.slice(), stderr: stderr.slice(-2000) };
      err ? reject(Object.assign(err, rec)) : resolve(rec);
    };
    child.stdout.setEncoding("utf8");
    child.stdout.on("data", (d) => {
      buf += d;
      let i;
      while ((i = buf.indexOf("\n")) >= 0) {
        const line = buf.slice(0, i).replace(/\r$/, "");
        buf = buf.slice(i + 1);
        if (!line.trim()) continue;
        let obj; try { obj = JSON.parse(line); } catch { obj = { unparsed: line }; }
        events.push(obj);
        if (Object.prototype.hasOwnProperty.call(obj, "text")) {
          const next = change(obj.text);
          child.stdin.write(JSON.stringify({ next }) + "\n");
        }
      }
    });
    child.stderr.setEncoding("utf8");
    child.stderr.on("data", (d) => { stderr += d; });
    child.on("error", finish);
    child.on("exit", (code) => {
      if (code !== 0) finish(new Error("app helper exit " + code));
      else finish();
    });
  });
}

function runEngineWriter(name, file) {
  return new Promise((resolve, reject) => {
    const code = 'import(' + JSON.stringify(pathToFileURL(CONFIG_JS).href) + ').then(function(m){m.addMcpServerConfig(process.argv[1], process.argv[2], {command:"node",args:["-e","//probe-engine"]});}).catch(function(e){console.error(e);process.exit(2);})';
    const p = spawn(NODE, ["-e", code, file, name], { stdio: ["ignore", "pipe", "pipe"] });
    let err = "";
    p.stderr.on("data", (d) => { err += d; });
    p.on("exit", (c) => c === 0 ? resolve() : reject(new Error("engine writer exit " + c + " " + err)));
  });
}

// 2) locked interleave: App helper + engine writer, 5 rounds
const results = [];
for (let i = 0; i < 5; i++) {
  const appName = "probeApp-" + i;
  const engName = "probeEngine-" + i;
  const appP = appLockedWrite(mcpPath, (text) => {
    const j = text ? JSON.parse(text) : {};
    j.mcpServers = j.mcpServers || {};
    j.mcpServers[appName] = { command: "node", args: ["-e", "//probe-app"] };
    return JSON.stringify(j, null, 2) + "\n";
  });
  const engP = runEngineWriter(engName, mcpPath);
  await Promise.all([appP, engP]);
  const cur = JSON.parse(fs.readFileSync(mcpPath, "utf8"));
  results.push({ round: i, hasApp: !!cur.mcpServers[appName], hasEngine: !!cur.mcpServers[engName], keys: Object.keys(cur.mcpServers).length });
}
const finalLocked = JSON.parse(fs.readFileSync(mcpPath, "utf8"));
const lockResidue = fs.existsSync(mcpPath + ".lock");

// 3) negative control: two plain (unlocked) read-modify-write processes with a barrier
const plainPath = path.join(caseDir, "mcp-unlocked.json");
fs.writeFileSync(plainPath, JSON.stringify({ mcpServers: { base: { command: "node" } } }, null, 2) + "\n");
const readyDir = path.join(caseDir, "ready");
fs.mkdirSync(readyDir, { recursive: true });
const plainWriter = (name, id) => new Promise((resolve, reject) => {
  const code = 'const fs=require("node:fs");' +
    'const p=process.argv[1],name=process.argv[2],id=process.argv[3],rd=process.argv[4];' +
    'const j=JSON.parse(fs.readFileSync(p,"utf8"));' +
    'fs.writeFileSync(rd+"/ready-"+id,"1");' +
    'const t0=Date.now();' +
    'const wait=function(){if(Date.now()-t0>2000){done();return;}if(fs.existsSync(rd+"/ready-0")&&fs.existsSync(rd+"/ready-1")){setTimeout(done,40);return;}setTimeout(wait,5);};' +
    'const done=function(){j.mcpServers[name]={command:"node"};fs.writeFileSync(p,JSON.stringify(j,null,2)+"\\n");};' +
    'wait();';
  const p = spawn(NODE, ["-e", code, plainPath, name, String(id), readyDir], { stdio: ["ignore", "pipe", "pipe"] });
  let err = "";
  p.stderr.on("data", (d) => { err += d; });
  p.on("exit", (c) => c === 0 ? resolve() : reject(new Error("plain writer exit " + c + " " + err)));
});
await Promise.all([plainWriter("plainA", 0), plainWriter("plainB", 1)]);
const finalPlain = JSON.parse(fs.readFileSync(plainPath, "utf8"));
const plainKeys = Object.keys(finalPlain.mcpServers);

// 4) static writer/consumer trace (verified against extracted source + engine dist)
const cfg = {
  classification: "FACT",
  engine: { cli: CLI, cliSha256: sha(CLI), mcpConfigJs: CONFIG_JS, mcpConfigSha256: sha(CONFIG_JS),
            helper: helperPath, helperProgramSha256: createHash("sha256").update(helperProgram).digest("hex") },
  rows: [
    { file: "settings.json", crossProcessWriters: true,
      writers: [
        { impl: "App SettingsManager._updateSettings -> ConfigStore.update(transaction: EngineService.settingsTransaction)",
          source: "app/lib/settings_manager.dart (settings section); app/lib/engine_service.dart:1578-1610; app/lib/settings_file_lock.dart:39+",
          lock: "proper-lockfile helper child: <file>.lock, realpath:false, stale=10000ms, retries:0 + 20ms loop (5s budget)" },
        { impl: "pi 1.5.0 FileSettingsStorage.withLock", source: "runtime/pi/pi-apk/dist/core/settings-manager.js:126-160",
          lock: "lockfile.lockSync(path,{realpath:false}); default stale" },
        { impl: "pi-powerline-footer writePowerlineSetting", source: "npm/pipocket-extensions/node_modules/pi-powerline-footer/index.ts:619-702 (sha ffb03250)",
          lock: "proper-lockfile lockSync(<file>, realpath:false, stale=10000); refuses unlocked write when PIPOCKET_NODE_BIN is set" } ],
      decision: "INHERIT DS1 common lock; no new writer" },
    { file: "auth.json", crossProcessWriters: true,
      writers: [
        { impl: "App SettingsManager.saveProviderCredential / deleteProviderCredential",
          source: "app/lib/settings_manager.dart (auth section)", lock: "same helper child; stale=30000ms for auth.json (settings_file_lock.dart LOCK_STALE_MS branch)" },
        { impl: "pi 1.5.0 FileAuthStorageBackend.withLock/withLockAsync", source: "runtime/pi/pi-apk/dist/core/auth-storage.js:45-147",
          lock: "lockSync(realpath:false) / async stale=30000ms" } ],
      decision: "INHERIT DS1 common lock; no new writer" },
    { file: "models.json", crossProcessWriters: false,
      writers: [ { impl: "App SettingsManager._updateModels (from _setProviderBaseUrl only)",
                   source: "app/lib/settings_manager.dart (_updateModels / _setProviderBaseUrl)", lock: "NONE: ConfigStore.update in-process queue + atomic write (no transaction parameter)" } ],
      readers: [ { impl: "pi ModelConfig.load (immutable snapshot, credential-blind)", source: "runtime/pi/pi-apk/dist/core/model-config.js:116-149 (no writeFileSync)" },
                 { impl: "App configuredProviders / provider pages", source: "app/lib/settings_manager.dart _readModelsJson" } ],
      decision: "NO lock added: engine is read-only, App is the only writer; no cross-process write contract exists" },
    { file: "engine_args.json", crossProcessWriters: false,
      writers: [ { impl: "App SettingsManager._updateEngineArgs", source: "app/lib/settings_manager.dart (engine args section)", lock: "NONE: App-private file" } ],
      readers: [ { impl: "App EngineService.start (args/env injection)", source: "app/lib/engine_service.dart" } ],
      engineReferences: 0,
      decision: "NO lock added: engine tree has zero references to engine_args.json; single-process writer" },
    { file: "mcp.json", crossProcessWriters: true,
      writers: [
        { impl: "App SettingsManager._updateMcpText (setMcpExposure/setMcpToolExposure)", source: "app/lib/settings_manager.dart (MCP section)",
          lock: "ConfigStore.update(transaction: settingsTransaction) -> helper child, <file>.lock stale=10000ms" },
        { impl: "pi 1.5.0 editMcpServers (update/add/removeMcpServerConfig)", source: "runtime/pi/pi-apk/dist/extensions/mcp/config.js:183-199",
          lock: "lockfile.lockSync(path,{realpath:false,stale:10000})" } ],
      readers: [ { impl: "pi loadMcpConfig (global + project read-only)", source: "runtime/pi/pi-apk/dist/extensions/mcp/config.js:107-123" },
                 { impl: "App readMcpText / mcpEntries", source: "app/lib/settings_manager.dart" } ],
      decision: "INHERIT DS1 common lock; real interleave test below" } ],
  realInterleave: {
    target: mcpPath,
    rounds: results,
    finalKeys: Object.keys(finalLocked.mcpServers),
    bothSurvivedEveryRound: results.every((r) => r.hasApp && r.hasEngine),
    lockResidueAfter: lockResidue,
    negativeControl: { target: plainPath, finalKeys: plainKeys, lostUpdate: plainKeys.length === 2 },
  },
  decisions: {
    productChangeNeeded: false,
    ds1InterfaceRequest: null,
    basis: "settings/auth/mcp already share the DS1 common lock (inherited); models.json and engine_args.json have no cross-process writer, so adding a lock would be speculative and is explicitly not done.",
  },
};
cfg.checks = {
  mcpLockedAllRoundsBothSurvive: results.every((r) => r.hasApp && r.hasEngine),
  mcpLockedFinalHasAllProbes: Object.keys(finalLocked.mcpServers).length === 11,
  mcpNoLockResidue: lockResidue === false,
  unlockControlLostUpdate: plainKeys.length === 2,
  appHelperExtractedFromSource: helperProgram.includes("proper-lockfile") && helperProgram.includes("settings-lock-helper failed"),
  engineWriterUsesRealModule: true,
};
cfg.pass = Object.values(cfg.checks).every(Boolean);
fs.writeFileSync(path.join(OUT, "P9-config-writers.json"), JSON.stringify(cfg, null, 2) + "\n");
console.log(JSON.stringify({ pass: cfg.pass, checks: cfg.checks, finalKeys: Object.keys(finalLocked.mcpServers).length, plainKeys: plainKeys.length }, null, 1));
process.exit(cfg.pass ? 0 : 1);

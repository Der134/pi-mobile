import fs from "node:fs";
import path from "node:path";
import { beginSession } from "./w4-rpc.mjs";
const root = process.env.W4_ROOT;
const settingsPath = path.join(root, "agent", "settings.json");
const projectSettingsPath = path.join(root, "cwd", ".pi", "settings.json");
const readJson = (p) => JSON.parse(fs.readFileSync(p, "utf8"));
const writeJson = (p, v) => { fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, JSON.stringify(v, null, 2) + "\n"); };

// A. 全局 scope：settings.json 带哨兵字段，/powerline placement above 应只新增 powerline，保留其他字段
const base = readJson(settingsPath);
base.w4Sentinel = { keep: true, n: 42 };
base.model = { provider: "w1faux", id: "w1-model" };
writeJson(settingsPath, base);
const beforeGlobal = fs.readFileSync(settingsPath, "utf8");
const s1 = beginSession({});
await s1.sleep(1800);
const p1 = await s1.request({ type: "prompt", message: "/powerline placement above" }, 20000);
await s1.sleep(1500);
const n1 = await s1.waitFor((o) => o.type === "extension_ui_request" && o.method === "notify" && String(o.message ?? "").includes("placement"), 12000);
await s1.sleep(800);
await s1.finish(path.join(root, "logs", "p5-global-raw.json"));
const afterGlobal = readJson(settingsPath);

// B. 项目 scope：cwd/.pi/settings.json 含 powerline 时写项目文件，不写全局
writeJson(projectSettingsPath, { powerline: { preset: "minimal" }, projSentinel: { keepProj: true } });
const globalBeforeProject = fs.readFileSync(settingsPath, "utf8");
const s2 = beginSession({});
await s2.sleep(1800);
const p2 = await s2.request({ type: "prompt", message: "/powerline placement below" }, 20000);
await s2.sleep(1500);
const n2 = await s2.waitFor((o) => o.type === "extension_ui_request" && o.method === "notify" && String(o.message ?? "").includes("placement"), 12000);
await s2.sleep(800);
await s2.finish(path.join(root, "logs", "p5-project-raw.json"));
const afterProject = readJson(projectSettingsPath);
const globalAfterProject = fs.readFileSync(settingsPath, "utf8");

// C. 命令/帧边界：/powerline 切换、/powerline-perf 等只产生 notify（footer/header/editor 无帧）
const s3 = beginSession({});
await s3.sleep(1800);
const cmds = ["/powerline", "/powerline", "/powerline-perf", "/todos", "/vibe off"];
const cmdResults = [];
for (const cmd of cmds) {
  const resp = await s3.request({ type: "prompt", message: cmd }, 20000);
  cmdResults.push({ cmd, disposition: resp?.data?.disposition ?? resp?.type });
  await s3.sleep(600);
}
const s3raw = await s3.finish(path.join(root, "logs", "p5-commands-raw.json"));
const raw3 = JSON.parse(fs.readFileSync(path.join(root, "logs", "p5-commands-raw.json"), "utf8"));
const methods = {};
for (const e of raw3.transcript) if (e.dir === "out" && e.obj?.type === "extension_ui_request") methods[e.obj.method] = (methods[e.obj.method] ?? 0) + 1;
const hasFactoryOnlyMethods = ["setFooter", "setHeader", "setEditorComponent", "custom"].filter((m) => methods[m]);
const nfoframes = raw3.transcript.filter((e) => e.dir === "out" && e.obj?.type === "extension_ui_request" && e.obj.method === "setWidget").map((e) => ({ key: e.obj.widgetKey, hasLines: Array.isArray(e.obj.widgetLines) }));

const out = {
  globalScope: {
    prompt: p1?.data ?? p1?.type,
    notify: n1?.message ?? null,
    settingsBeforeHadSentinel: JSON.parse(beforeGlobal).w4Sentinel ?? null,
    settingsAfter: afterGlobal,
    packagesPreserved: JSON.stringify(afterGlobal.packages) === JSON.stringify(JSON.parse(beforeGlobal).packages),
    sentinelPreserved: JSON.stringify(afterGlobal.w4Sentinel) === JSON.stringify(JSON.parse(beforeGlobal).w4Sentinel),
    modelPreserved: JSON.stringify(afterGlobal.model) === JSON.stringify(JSON.parse(beforeGlobal).model),
  },
  projectScope: {
    prompt: p2?.data ?? p2?.type,
    notify: n2?.message ?? null,
    projectAfter: afterProject,
    projSentinelPreserved: JSON.stringify(afterProject.projSentinel) === JSON.stringify({ keepProj: true }),
    projectPowerlinePresetPreserved: afterProject.powerline?.preset === "minimal",
    globalUnchanged: globalAfterProject === globalBeforeProject,
  },
  commands: { cmdResults, methods, factoryOnlyMethods: hasFactoryOnlyMethods, setWidgetFrames: nfoframes },
};
fs.writeFileSync(path.join(root, "logs", "p5-powerline-summary.json"), JSON.stringify(out, null, 1));
console.log(JSON.stringify({
  global: { notify: out.globalScope.notify, packages: out.globalScope.packagesPreserved, sentinel: out.globalScope.sentinelPreserved, model: out.globalScope.modelPreserved, powerline: out.globalScope.settingsAfter.powerline },
  project: { notify: out.projectScope.notify, projSentinel: out.projectScope.projSentinelPreserved, preset: out.projectScope.projectPowerlinePresetPreserved, globalUnchanged: out.projectScope.globalUnchanged, powerline: out.projectScope.projectAfter.powerline },
  commands: cmdResults,
  methods,
  factoryOnlyMethods: hasFactoryOnlyMethods,
}));

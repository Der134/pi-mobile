// W4 探针扩展：session_start 写环境 JSON（工具清单/版本），并注册 w4-ui 命令直接触发
// ctx.ui 的四种对话框/并发/超时/清除。不修改任何六包源码、不联网、不调用模型。
import fs from "node:fs";
import { PI_AI_VERSION } from "@earendil-works/pi-ai";
import * as piCoding from "@earendil-works/pi-coding-agent";

export default function (pi: any) {
  pi.on("session_start", async (_e: any, ctx: any) => {
    const out = {
      mode: ctx.mode,
      hasUI: ctx.hasUI,
      piAiVersion: PI_AI_VERSION,
      piCodingVersion: (piCoding as any).VERSION ?? "unknown",
      tools: pi.getAllTools().map((t: any) => ({ name: t.name, description: (t.description ?? "").slice(0, 120) })),
      commands: pi.getCommands().map((c: any) => c.name),
      pid: process.pid,
      execPath: process.execPath,
      cwd: process.cwd(),
    };
    if (process.env.W4_PROBE_OUT) fs.writeFileSync(process.env.W4_PROBE_OUT, JSON.stringify(out, null, 1));
  });
  pi.registerCommand("w4-ui", {
    description: "W4 UI probe: select|confirm|input|editor|concurrent|timeout|timeout-confirm|ff|ff-clear",
    handler: async (args: string, ctx: any) => {
      const mode = (args || "").trim();
      const notify = (m: string) => ctx.ui.notify(m, "info");
      if (mode === "select") {
        const v = await ctx.ui.select("W4 select title", ["Alpha", "Beta"]);
        notify("W4 select result=" + JSON.stringify(v));
      } else if (mode === "confirm") {
        const v = await ctx.ui.confirm("W4 confirm title", "W4 confirm message");
        notify("W4 confirm result=" + JSON.stringify(v));
      } else if (mode === "input") {
        const v = await ctx.ui.input("W4 input title", "w4-placeholder");
        notify("W4 input result=" + JSON.stringify(v));
      } else if (mode === "editor") {
        const v = await ctx.ui.editor("W4 editor title", "prefill-line1\nprefill-line2");
        notify("W4 editor result=" + JSON.stringify(v));
      } else if (mode === "concurrent") {
        const p1 = ctx.ui.select("W4 concurrent A", ["A1", "A2"]);
        const p2 = ctx.ui.confirm("W4 concurrent B", "W4 concurrent B message");
        const [a, b] = await Promise.all([p1, p2]);
        notify("W4 concurrent results=" + JSON.stringify([a, b]));
      } else if (mode === "timeout") {
        const t0 = Date.now();
        const v = await ctx.ui.select("W4 timeout title", ["T1", "T2"], { timeout: 2500 });
        notify("W4 timeout result=" + JSON.stringify(v) + " elapsed=" + (Date.now() - t0));
      } else if (mode === "timeout-confirm") {
        const t0 = Date.now();
        const v = await ctx.ui.confirm("W4 timeout confirm title", "auto cancel?", { timeout: 2500 });
        notify("W4 timeout-confirm result=" + JSON.stringify(v) + " elapsed=" + (Date.now() - t0));
      } else if (mode === "ff") {
        notify("W4 notify info");
        ctx.ui.notify("W4 notify warning", "warning");
        ctx.ui.setStatus("w4-status", "W4 status text");
        ctx.ui.setWidget("w4-widget-a", ["w4-a line1", "\u001b[31mw4-a red\u001b[39m line2"]);
        ctx.ui.setWidget("w4-widget-b", ["w4-b line1"]);
        ctx.ui.setTitle("W4 title");
        ctx.ui.setEditorText("W4 editor text");
        notify("W4 ff done");
      } else if (mode === "ff-clear") {
        ctx.ui.setStatus("w4-status", undefined);
        ctx.ui.setWidget("w4-widget-a", undefined);
        ctx.ui.setWidget("w4-widget-b", undefined);
        ctx.ui.setTitle(undefined);
        ctx.ui.setEditorText("");
        notify("W4 ff cleared");
      } else {
        notify("W4 ui probe: unknown mode=" + mode);
      }
    },
  });
}

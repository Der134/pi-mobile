// W4 P-E 临时扩展：通过命令 /w4-dialog 触发对话框（session_start 里直接 await
// 对话框会在 RPC stdin reader attach 之前死锁，见 W4-PROTOCOL 真实错误记录）。
import fs from "node:fs";

export default function (pi: any) {
  const out = process.env.W4_PROBE_OUT!;
  const scenario = process.env.W4_SCENARIO ?? "load";
  const report: any = {
    scenario, started: false,
    steps: [], uiMethods: [], mode: null, hasUI: null,
  };
  const save = () => fs.writeFileSync(out, JSON.stringify(report, null, 1));
  save();

  pi.on("session_start", async (_e: any, ctx: any) => {
    report.started = true;
    report.mode = ctx.mode;
    report.hasUI = ctx.hasUI ?? null;
    report.uiMethods = ["select", "confirm", "input", "editor"].filter((m) => typeof ctx.ui?.[m] === "function");
    save();
  });

  pi.registerCommand("w4-dialog", {
    description: "W4 probe dialogs",
    handler: async (_args: string, ctx: any) => {
      const step = async (name: string, fn: () => Promise<any>) => {
        const t0 = Date.now();
        try {
          const v = await fn();
          report.steps.push({ name, ok: true, value: v, elapsedMs: Date.now() - t0 });
        } catch (e) {
          report.steps.push({ name, ok: false, error: String(e), elapsedMs: Date.now() - t0 });
        }
        save();
      };
      if (scenario === "select") await step("select", () => ctx.ui.select("W4-SELECT", ["Alpha", "Beta"]));
      if (scenario === "confirm") await step("confirm", () => ctx.ui.confirm("W4-CONFIRM", "ok?"));
      if (scenario === "input") await step("input", () => ctx.ui.input("W4-INPUT", "placeholder"));
      if (scenario === "editor") await step("editor", () => ctx.ui.editor("W4-EDITOR", "prefill-line"));
      if (scenario === "cancel") await step("select", () => ctx.ui.select("W4-CANCEL", ["X"]));
      if (scenario === "timeout") {
        const t0 = Date.now();
        const v = await ctx.ui.select("W4-TIMEOUT", ["A"], { timeout: 400 });
        report.steps.push({ name: "timeout-select", ok: true, value: v, elapsedMs: Date.now() - t0 });
        save();
        const v2 = await ctx.ui.confirm("W4-AFTER-TIMEOUT", "still alive?");
        report.steps.push({ name: "after-timeout-confirm", ok: true, value: v2 });
        save();
      }
      if (scenario === "concurrent") {
        const [c, i] = await Promise.all([
          ctx.ui.confirm("W4-CONC-1", "first"),
          ctx.ui.input("W4-CONC-2", "second"),
        ]);
        report.steps.push({ name: "concurrent", ok: true, value: { confirm: c, input: i } });
        save();
      }
      if (scenario === "restart-wait") {
        await ctx.ui.confirm("W4-RESTART-PENDING", "waiting");
        report.steps.push({ name: "should-not-complete", ok: true, value: "resolved-before-kill" });
        save();
      }
      report.done = true;
      report.doneAt = Date.now();
      save();
      return "w4-dialog-done";
    },
  });
}

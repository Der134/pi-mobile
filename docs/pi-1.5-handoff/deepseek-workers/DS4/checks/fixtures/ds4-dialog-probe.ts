// DS4 own fixture: exercise the four RPC dialog primitives + concurrency + timeout.
// Not a product extension; used only to collect request/response/result frames.
import fs from "node:fs";

export default function (pi: any) {
  pi.registerCommand("ds4-dialogs", {
    description: "DS4 dialog probe fixture",
    handler: async (_args: string, ctx: any) => {
      const steps: any[] = [];
      const sel = await ctx.ui.select("DS4 select probe", ["Alpha", "Beta"]);
      steps.push({ kind: "select", value: sel ?? null });
      const conf = await ctx.ui.confirm("DS4 confirm probe", "Proceed with DS4 confirm probe?");
      steps.push({ kind: "confirm", value: conf ?? null });
      const inp = await ctx.ui.input("DS4 input probe", "type ds4 input");
      steps.push({ kind: "input", value: inp ?? null });
      const ed = await ctx.ui.editor("DS4 editor probe", "prefill-ds4");
      steps.push({ kind: "editor", value: ed ?? null });
      const p1 = ctx.ui.select("DS4 concurrent select", ["One", "Two"]);
      const p2 = ctx.ui.confirm("DS4 concurrent confirm", "concurrent confirm?");
      steps.push({ kind: "concurrent", select: (await p1) ?? null, confirm: (await p2) ?? null });
      const t0 = Date.now();
      const to = await ctx.ui.select("DS4 timeout select", ["X", "Y"], { timeout: 600 });
      steps.push({ kind: "timeout", value: to ?? null, elapsedMs: Date.now() - t0 });
      const out = process.env.DS4_DIALOG_OUT;
      if (out) fs.writeFileSync(out, JSON.stringify(steps, null, 2));
      ctx.ui.notify("DS4 dialogs probe done", "info");
    },
  });
}

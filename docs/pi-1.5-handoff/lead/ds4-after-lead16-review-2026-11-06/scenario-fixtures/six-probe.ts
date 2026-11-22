import fs from "node:fs";

export default function (pi: any) {
  pi.on("session_start", async (_event: any, ctx: any) => {
    const out = process.env.SIX_PROBE_OUT;
    if (!out) return;
    const data: any = { capturedAt: new Date().toISOString(), cwd: ctx?.cwd ?? null,
      mode: ctx?.mode ?? null, model: ctx?.model ? { provider: ctx.model.provider ?? null, id: ctx.model.id ?? null } : null };
    try {
      const tools = pi.getAllTools?.() ?? [];
      data.toolCount = tools.length;
      data.tools = tools.map((t: any) => ({ name: t.name, source: t.source ?? t.extension ?? null,
        exposure: t.exposure ?? null, description: (t.description ?? "").slice(0, 160) }));
    } catch (e) { data.toolsError = String(e); }
    try {
      const active = pi.getActiveTools?.() ?? [];
      data.activeToolCount = active.length;
      data.activeTools = active.map((t: any) => (typeof t === "string" ? t : t?.name ?? String(t)));
    } catch (e) { data.activeToolsError = String(e); }
    try {
      const cmds = pi.getCommands?.() ?? [];
      data.commandCount = cmds.length;
      data.commands = cmds.map((c: any) => ({ name: c.name, source: c.source ?? null,
        description: (c.description ?? "").slice(0, 160) }));
    } catch (e) { data.commandsError = String(e); }
    fs.writeFileSync(out, JSON.stringify(data, null, 2));
  });
}

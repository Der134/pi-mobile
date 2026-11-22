
import fs from "node:fs";
import { PI_AI_VERSION } from "@earendil-works/pi-ai";
import * as piTui from "@earendil-works/pi-tui";
import * as piCoding from "@earendil-works/pi-coding-agent";

export default function (pi: any) {
  pi.on("session_start", async (_e: any, ctx: any) => {
    let tuiVersion = "?";
    try { tuiVersion = (piTui as any).VERSION ?? (piTui as any).PI_TUI_VERSION ?? "unknown"; } catch {}
    const out = {
      mode: ctx.mode,
      hasUI: ctx.hasUI,
      piAiVersion: PI_AI_VERSION,
      piCodingVersion: (piCoding as any).VERSION ?? "unknown",
      tuiVersion,
      tools: pi.getAllTools().map((t: any) => t.name),
      commandCount: pi.getCommands().length,
      pid: process.pid,
      execPath: process.execPath,
      cwd: process.cwd(),
    };
    fs.writeFileSync(process.env.W1_PROBE_OUT!, JSON.stringify(out, null, 1));
  });
}

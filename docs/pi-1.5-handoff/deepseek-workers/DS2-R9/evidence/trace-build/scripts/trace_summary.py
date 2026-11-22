from pathlib import Path
p=Path(r"D:\PiAndroidTemp\workspaces\lead-r8-verify-20261107-7f3a9b\trace-build\tablet-LEADTRACE.log")
runs=[]; cur={}
for line in p.read_text(encoding="utf-8").splitlines():
    parts=line.split("LEADTRACE ")
    if len(parts)!=2: continue
    k,t=parts[1].split(); t=int(t)
    if k=="stop_clicked":
        if cur: runs.append(cur)
        cur={}
    cur[k]=t
if cur: runs.append(cur)
for i,r in enumerate(runs,1):
    print("run",i,"total_ms",round((r["fg_stop_after"]-r["stop_clicked"])/1000,1) if "fg_stop_after" in r else None,
          "exit_ms",round((r["exit_confirmed"]-r["stop_clicked"])/1000,1) if "exit_confirmed" in r else None,
          "marker_ms",round((r["marker_after"]-r["marker_before"])/1000,1) if "marker_after" in r else None,
          "fg_ms",round((r["fg_stop_after"]-r["fg_stop_before"])/1000,1) if "fg_stop_after" in r else None)


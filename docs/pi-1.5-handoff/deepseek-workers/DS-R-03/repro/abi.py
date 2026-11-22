import zipfile
apk = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/pipocket-engine16-lead-debug.apk"
with zipfile.ZipFile(apk) as z:
    libs = [n for n in z.namelist() if n.startswith("lib/")]
    abis = sorted({n.split("/")[1] for n in libs})
    print("ABIS:", abis)
    print("LIB_SAMPLE:", libs[:6])

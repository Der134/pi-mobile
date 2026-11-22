import json
D = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4\checks"
d = json.load(open(D + r"\P5e-logic.json", encoding="utf-8"))
for k in ("exit","seconds","dartFileBanners","passLines","failLines","failedFiles","summaryLines","allPassed","stdoutSha256"):
    print(k, "=", d[k])

### A. pi 1.0.4 原样 + .ts 扩展（预期 jiti 缺失）
- verdict: (no response)
- jiti 缺失报错: true
- stderr 摘要: Error: Failed to load extension "F:\workspace\pi-mobile\pipocket\fixtures\uidemo2.ts": Failed to load extension: Cannot find module 'jiti' | Require stack: | - F:\workspace\pi-mobile\_scratch\pi-subagents-recon-2026-10-11\pi104\pi-apk\dist\bundle\chunks\jiti-static-loader-E6ANQD5T.js | Hint: Start without extensions using "pi -ne".

### B. 同一 pi 1.0.4 + NODE_PATH 指向含 jiti 的 node_modules
- verdict: get_commands success=true total=1 has_uidemo2=true
- jiti 缺失报错: false
- stderr 摘要: (empty)

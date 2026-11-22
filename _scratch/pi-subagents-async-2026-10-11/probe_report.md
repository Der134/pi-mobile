# 异步子代理可行性探针 v2

## 0 基础
- execPath = `/data/app/~~Jt4mlODGNe0-kmMbVNUNZg==/com.pipocket.pipoc-geP1VLy6VFNJmQXVj2LvJg==/lib/arm64/libnode.so`
- node v26.4.0 · uid=10304 · TMPDIR=/data/user/0/com.pipocket.pipoc/cache

## 1 符号链接 `/data/user/0/com.pipocket.pipoc/files/bin/node` → libnode.so
- created=true err=- x_ok=true x_err=-

## 2 exec 实验
- **directExecPath** status=0 err=- stdout="A-OK" stderr=""
- **symlinkFullPath** status=0 err=- stdout="B1-OK" stderr=""
- **symlinkViaPath** status=0 err=- stdout="B2-OK" stderr=""
- **nodejsViaPath** status=0 err=- stdout="B3-OK" stderr=""
- **symlinkRunScript** status=0 err=- stdout="SCRIPT-OK /data/app/~~Jt4mlODGNe0-kmMbVNUNZg==/com.pipocket.pipoc-geP1VLy6VFNJmQXVj2LvJg==/lib/arm64/libnode.so /data/user/0/com.pipocket.pipoc/files/bin/probe-script.js" stderr=""
- **privateCopy** status=- err=EACCES(spawnSync /data/user/0/com.pipocket.pipoc/files/bin/nodecopy EACCES) stdout="" stderr="" copy{x_ok=true,x_err=null}
- **bareNodeNoPath** status=- err=EACCES(spawnSync node EACCES) stdout="" stderr=""

## 3 pi-subagents 宿主解析
- piPackageRoot = "/data/data/com.pipocket.pipoc/files/pi-apk"
- installedRoot = null
- isAsyncAvailable = true
- resolveNodeExecutable() = "node"（现进程）
- resolveNodeExecutable(<link>) = "/data/user/0/com.pipocket.pipoc/files/bin/node"（模拟：引擎经符号链接启动）
- peer 别名：resolved=12 missing=0 

## 4 其它
- `readdirApp` = "EACCES"
- `tmpWrite` = "EACCES"
- `pihomeBin` = ["node","nodejs","probe-script.js"]

# Run-IsolatedHostCase.ps1 —— 宿主测试超时隔离入口（交 DS5）

## 为什么需要它

package:test 在某用例自己的 timeout 到期时**不会取消**该用例仍在跑的异步工作。同一进程/isolate 的下一个用例会读到同一个进程内安装状态（本轮实测：超时后 **1 ms** 下一项就开始了，且 `@inProcessGuardHeld=true`@）。leader 日志里 18 与 47 就是这么被污染的。

## 它做什么

把**一个需要安装状态的用例**放进**自己的进程**，并加硬墙钟上限：

- 启动真实 `flutter test --no-pub --machine --concurrency=1 <TestFile> [--plain-name <NamePattern>]`（名字含空格会正确加引号）。
- 到达 `-HardTimeoutSec` 只 `taskkill /PID <自己的 pid> /T` —— 不碰别人的进程。
- 结束后统计**本次新增**的 `flutter_tester|dart` 进程，写进输出的 `leakedProcesses`。
- 输出一行 JSON：`argv`、退出码、每个用例 result 与耗时、泄漏进程、machine 日志与 stderr 路径。

## 用法

    $a = @{
      AppDir       = 'D:\<task>\repo\app'
      TestFile     = 'test/host/leader_settings_closeout_test.dart'
      NamePattern  = 'first save fails closed if bundled runtime cannot be prepared'
      Phase        = 'r1after'
      HardTimeoutSec = 180
      ResultDir    = 'D:\<task>\checks\iso-results'
    }
    & .\Run-IsolatedHostCase.ps1 @a

环境变量按被测文件自身要求设置（例如 closeout 需要 `DS1_CLOSEOUT_ROOT` / `DS1_CLOSEOUT_NODE` / `DS1_CLOSEOUT_PHASE`）。

## 本轮实测

| 调用 | 结果 |
|---|---|
| 真实受害者单例 | exit 0、success、**146 ms**、`leakedProcesses: []` |
| 含空格名字的 `--plain-name` | 修复引号后只跑目标用例（修复前会把名字拆成多个测试路径——见 REPORT §7.5 的意外运行披露） |

## 边界

- 它只解决**宿主测试**的进程隔离；不改产品、不改测试断言、不替代设备验收。
- 超时仍会留下磁盘残留（staging 无 marker），这在产品侧应可见拒绝；本轮只记录残留形态，未重复验证拒绝文本。

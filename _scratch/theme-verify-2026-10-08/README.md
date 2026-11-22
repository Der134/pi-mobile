# theme-verify-2026-10-08 — A11「22 套主题逐套真机检验」证据索引

> 设备：Xiaomi Pad 7S Pro / serial `02888C1205441540`（平板横屏四栏）。
> 版本：**v1.1.11 / 123**（pipoc 包 sha256 `358de7ce…33ee`；交付记录 `pipocket/releases/VERSIONS-v1.1.11.md`）。
> 纪律：本目录只增不删；结论已外迁 `pipocket/docs/acceptance.md` §12、`pipocket/docs/progress.md` phase-87、根 `CHANGELOG.md`。

## 逐套截图（22/22，均经 read_image 逐张复核）

| 文件 | 主题 | 复核 |
|---|---|---|
| `a11_01_bento.png` … `a11_22_pipog.png` | 01 Bento → 22 PiPoG（编号即顺序，文件名含 id） | ✅ 22/22（拼图 + 总览） |
| `a11_pipog_flavor.png` / `a11_pipog_board.png` | pipog flavor 官方深色 22 的整屏与签名板裁剪 | ✅ |

## 复核拼图（用 `make_sheets.py` 生成）

| 文件 | 内容 |
|---|---|
| `review_board_1.png` | 01–08 主题签名板裁剪（2×4，含编号/名称/LIGHT-DARK/真实数据） |
| `review_board_2.png` | 09–16 同上 |
| `review_board_3.png` | 17–22 同上 |
| `review_contact_full.png` | 22 张整屏缩略（4×6 宫格）用于整体视觉走查 |

**复核结论**：22 套身份与编号逐一对上；无溢出/错位；字体（Space Grotesk / Newsreader / Cinzel / Righteous /
IBM Plex Mono 等）与签名特效（毛玻璃、硬阴影、真黑、透视网格、极光、皮革、斑马警示）均在真机生效；
官方 22 PiPoG 深色 DARK 与浅变体都验证过。

## 方法与脚本

- 切换脚本：每套「设置(95,755) → 外观(340,1722) → 选择主题(2953,1359) →（13–22 需上滑一次）→ 卡片坐标 → 关闭(2328,279) → 聊天(95,610) → screencap」。
- `make_sheets.py`：Pillow 拼图（bundled Python）。
- 已知坑：选择器无 uiautomator 文本节点 ⇒ 只能按截图坐标点选，每轮必须**重新打开**选择器（首轮误按导致 5 张同图，已修正）。

## 残余（已登记 TODO A11）

- 手机侧（OPPO PMA110）按用户要求延后复验；本轮仅平板。
- 逐主题「像素级还原」不承诺（验收口径 = 令牌级 + 签名特效）。

# fonts-2026-10-08 — 22 套主题字体资产来源与许可

> 用途：PiPocket v1.1.11 为 22 套主题引入的 11 族开源字体（拉丁字形；中文继续用内置 Noto Sans/Serif SC）。
> 已落库至 `pipocket/app/assets/fonts/`（许可文本 `OFL-*.txt` 随包），本目录为**下载源与原始文件归档**。

## 来源（google/fonts，OFL）

| 家族 | 上游文件 | 本地文件 | 大小 |
|---|---|---|---|
| Plus Jakarta Sans | `ofl/plusjakartasans/PlusJakartaSans[wght].ttf` | `PlusJakartaSans-VF.ttf` | 176,288 B |
| Inter | `ofl/inter/Inter[opsz,wght].ttf` | `Inter-VF.ttf` | 876,576 B |
| Space Grotesk | `ofl/spacegrotesk/SpaceGrotesk[wght].ttf` | `SpaceGrotesk-VF.ttf` | 136,676 B |
| Orbitron | `ofl/orbitron/Orbitron[wght].ttf` | `Orbitron-VF.ttf` | 38,576 B |
| Syne | `ofl/syne/Syne[wght].ttf` | `Syne-VF.ttf` | 146,980 B |
| Outfit | `ofl/outfit/Outfit[wght].ttf` | `Outfit-VF.ttf` | 110,884 B |
| Manrope | `ofl/manrope/Manrope[wght].ttf` | `Manrope-VF.ttf` | 164,700 B |
| Cinzel | `ofl/cinzel/Cinzel[wght].ttf` | `Cinzel-VF.ttf` | 125,468 B |
| Newsreader | `ofl/newsreader/Newsreader[opsz,wght].ttf` | `Newsreader-VF.ttf` | 451,664 B |
| Righteous | `ofl/righteous/Righteous-Regular.ttf` | `Righteous-Regular.ttf` | 43,104 B |
| VT323 | `ofl/vt323/VT323-Regular.ttf` | `VT323-Regular.ttf` | 153,116 B |
| IBM Plex Mono | `ofl/ibmplexmono/IBMPlexMono-{Regular,Medium,SemiBold,Bold}.ttf` | 同名 | 550,284 B（4 文件） |

许可：各家族 `OFL.txt`（SIL Open Font License 1.1），已作为 `OFL-<Family>.txt` 随 App 资产入库。
下载时间：2026-10-08；下载方式：`Invoke-WebRequest` → `raw.githubusercontent.com/google/fonts/main/ofl/...`。

## 映射（`pipocket/app/lib/ui/theme_specs.dart` 的 `piThemeFonts`）

- 01/03/07/08/10/18 → Plus Jakarta Sans；02/06/11/20 → Inter；04/09 → Space Grotesk；05 → Syne（标题）+ Inter；
  12 → Newsreader；13 → Cinzel（标题）+ Manrope；15 → Outfit；16 → Righteous（标题）+ Space Grotesk；
  17 → VT323（标题/等宽）+ Inter；19/20 → IBM Plex Mono；14 → JetBrains Mono；21/22 → Noto（不变）。
- fallback 链见 `app/lib/theme.dart` 的 `piFallbackOf()`：拉丁字缺中文字形 → Noto Sans/Serif SC。

## 体积影响（实测）

- 源文件新增 ≈2.8 MiB；APK 由 70.4MB（v1.1.10 主题构建）→ **71.8MB**，交付口径 v1.1.10 73,747,214 B →
  v1.1.11 **75,261,202 B（+1,513,988 B）**（见 `pipocket/releases/VERSIONS-v1.1.11.md`）。

## 备注

- 设计稿点名的商用字体（Helvetica Neue / SF Pro / Clash Display / MS Sans / Georgia / Futura 等）**不可随包分发**，
  已按「可自由分发 + 观感最接近」原则替换；替换对照见各主题规格 `fontLabel` 与本次映射表。

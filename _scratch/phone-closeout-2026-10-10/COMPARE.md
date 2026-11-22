# 手机侧 22×7 比对（稿直读 ↔ 真机直读，双方都是 sRGB）

> 稿 = `UI-Design-Gemini/renders/<id>_phone_*.png`（**直读**，LESSONS L56）；
> 真机 = `_scratch/phone-closeout-2026-10-10/sweep/NN/<view>.png`（**直读**）。
> ⚠️ 该手机 screencap 是 sRGB（PNG `srgb` 标记 + raw=规格逐字节；锚点自证见 compare.py）；
> **不得**套用平板的 P3→sRGB 管线（那会把 #1E56D0 转成 #0057D8，制造假差异）。
> 口径：手机稿无系统状态栏、无 App 底部导航，且真机页面结构随主题签名变化 ⇒ **只比令牌与健全性**，
> 「稿有/机无」与「机有/稿无」一律记为 chrome 差异（不计缺陷）。

| 套 | 主题 | 视图 | 主色覆盖率 | 稿前 3 主色 | canvas | pane | accent | 非白比 |
|---|---|---|---|---|---|---|---|---|
| 01 | bento | chat | 92.1% | #F8F8F4, #FCFCFC, #1C54D0 | ✓ | ✓ | ✓ | 0.1783 |
| 01 | bento | engine | 83.6% | #FCFCFC, #F8F8F4, #1C54D0 | ✓ | ✓ | ✓ | 0.4312 |
| 01 | bento | settings | 81.7% | #F0ECE4, #FCFCFC, #1C54D0 | ✓ | ✓ | ✓ | 0.1685 |
| 01 | bento | hub | 92.5% | #F8F8F4, #FCFCFC, #F8F4F4 | ✓ | ✓ | ✓ | 0.0621 |
| 01 | bento | drawer | 94.8% | #70706C, #FCFCFC, #1C54D0 | ✓ | ✓ | ✓ | 0.5029 |
| 01 | bento | oauth | 94.7% | #F8F8F4, #FCFCFC, #1C54D0 | ✓ | ✓ | ✓ | 0.7355 |
| 01 | bento | landscape | 91.3% | #F8F8F4, #FCFCFC, #1C54D0 | ✓ | ✓ | ✓ | 0.19 |
| 02 | swiss | chat | 96.0% | #FCFCFC, #E40000, #000000 | ✓ | ✓ | ✓ | 0.0597 |
| 02 | swiss | engine | 94.6% | #FCFCFC, #000000, #E40000 | ✓ | ✓ | ✓ | 0.0763 |
| 02 | swiss | settings | 93.9% | #F8F8F8, #FCFCFC, #F4F4F4 | ✓ | ✓ | ✓ | 0.0598 |
| 02 | swiss | hub | 97.4% | #FCFCFC, #000000, #E40000 | ✓ | ✓ | ✓ | 0.0197 |
| 02 | swiss | drawer | 97.5% | #707070, #FCFCFC, #E40000 | ✓ | ✓ | ✓ | 0.4889 |
| 02 | swiss | oauth | 98.2% | #FCFCFC, #E40000, #000000 | ✓ | ✓ | ✓ | 0.7297 |
| 02 | swiss | landscape | 96.4% | #FCFCFC, #E40000, #000000 | ✓ | ✓ | ✓ | 0.068 |
| 03 | glass | chat | 38.6% | #F8CCE8, #F8D0E8, #2460E8 | ✓ | ✓ | ✓ | 0.9922 |
| 03 | glass | engine | 40.3% | #F8E8F4, #F4ECF8, #FCE8F4 | ✓ | ✓ | ✓ | 0.4339 |
| 03 | glass | settings | 37.8% | #ECF0FC, #E8ECFC, #F8E4F4 | ✓ | ✓ | ✓ | 0.9793 |
| 03 | glass | hub | 34.1% | #F8CCE8, #ECF0FC, #F8D0E8 | ✓ | ✓ | ✓ | 0.9255 |
| 03 | glass | drawer | 73.9% | #F0ECF0, #F8F4F8, #646470 | ✓ | ✓ | ✓ | 0.9835 |
| 03 | glass | oauth | 40.0% | #D8E0FC, #F8CCE8, #2460E8 | ✓ | ✓ | ✓ | 0.9911 |
| 03 | glass | landscape | 36.4% | #E0E4FC, #E4E0F8, #D8E0FC | ✓ | ✓ | ✓ | 0.9826 |
| 04 | neubrutalism | chat | 95.5% | #FCFCF0, #FCFCFC, #FCDC58 | ✓ | ✓ | ✓ | 0.9998 |
| 04 | neubrutalism | engine | 94.3% | #FCFCFC, #FCFCF0, #000000 | ✓ | ✓ | ✓ | 0.5836 |
| 04 | neubrutalism | settings | 94.3% | #FCF8D0, #FCFCFC, #FCFCF0 | ✓ | ✓ | ✓ | 0.4604 |
| 04 | neubrutalism | hub | 95.2% | #FCFCF0, #FCFCFC, #000000 | ✓ | ✓ | ✓ | 0.9253 |
| 04 | neubrutalism | drawer | 93.3% | #70706C, #FCFCFC, #000000 | ✓ | ✓ | ✓ | 0.5154 |
| 04 | neubrutalism | oauth | 98.0% | #FCFCF0, #FCFCFC, #FCDC58 | ✓ | ✓ | ✓ | 0.7448 |
| 04 | neubrutalism | landscape | 96.0% | #FCFCF0, #FCFCFC, #FCDC58 | ✓ | ✓ | ✓ | 0.9998 |
| 05 | exaggerated | chat | 95.6% | #FCFCFC, #FC007C, #E4E4E8 | ✓ | ✓ | ✓ | 0.8444 |
| 05 | exaggerated | engine | 92.7% | #FCFCFC, #E4E4E8 | ✓ | ✓ | ✓ | 0.3851 |
| 05 | exaggerated | settings | 93.2% | #F8F8F8, #FCFCFC, #F8E4F0 | ✓ | ✓ | ✓ | 0.3302 |
| 05 | exaggerated | hub | 95.5% | #FCFCFC, #FC007C | ✓ | ✓ | ✓ | 0.927 |
| 05 | exaggerated | drawer | 97.2% | #707070, #FCFCFC, #FC007C | ✓ | ✓ | ✓ | 0.4889 |
| 05 | exaggerated | oauth | 97.1% | #FCFCFC, #FC007C | ✓ | ✓ | ✓ | 0.7295 |
| 05 | exaggerated | landscape | 96.1% | #FCFCFC, #FC007C, #E4E4E8 | ✓ | ✓ | ✓ | 0.8603 |
| 06 | flat | chat | 95.4% | #F4F4F8, #FCFCFC, #1C88E4 | ✓ | ✓ | ✓ | 0.0483 |
| 06 | flat | engine | 93.4% | #FCFCFC, #F4F4F8, #1C88E4 | ✓ | ✓ | ✓ | 0.1511 |
| 06 | flat | settings | 91.5% | #FCFCFC, #F4F4F8, #E0F0FC | ✓ | ✓ | ✓ | 0.0631 |
| 06 | flat | hub | 95.5% | #F4F4F8, #FCFCFC, #1C88E4 | ✓ | ✓ | ✓ | 0.0196 |
| 06 | flat | drawer | 97.0% | #6C6C70, #FCFCFC, #1C88E4 | ✓ | ✓ | ✓ | 0.662 |
| 06 | flat | oauth | 97.0% | #F4F4F8, #FCFCFC, #1C88E4 | ✓ | ✓ | ✓ | 0.7328 |
| 06 | flat | landscape | 95.9% | #F4F4F8, #FCFCFC, #1C88E4 | ✓ | ✓ | ✓ | 0.0617 |
| 07 | dimensional | chat | 89.5% | #F0F4F8, #FCFCFC, #2460E8 | ✓ | ✓ | ✓ | 0.9084 |
| 07 | dimensional | engine | 80.0% | #FCFCFC, #F0F4F8, #ECF0F4 | ✓ | ✓ | ✓ | 0.4008 |
| 07 | dimensional | settings | 83.6% | #FCFCFC, #ECF0FC, #ECF0F4 | ✓ | ✓ | ✓ | 0.3381 |
| 07 | dimensional | hub | 89.9% | #F0F4F8, #FCFCFC, #ECF0F4 | ✓ | ✓ | ✓ | 0.9273 |
| 07 | dimensional | drawer | 92.0% | #6C6C70, #FCFCFC, #2460E8 | ✓ | ✓ | ✓ | 0.4978 |
| 07 | dimensional | oauth | 90.0% | #F0F4F8, #FCFCFC, #2460E8 | ✓ | ✓ | ✓ | 0.7327 |
| 07 | dimensional | landscape | 91.6% | #F0F4F8, #FCFCFC, #2460E8 | ✓ | ✓ | ✓ | 0.9472 |
| 08 | softui | chat | 89.3% | #ECF0F4, #3880F4 | ✓ | ✓ | ✓ | 0.9887 |
| 08 | softui | engine | 84.6% | #ECF0F4, #E0E8F0, #F0F4F8 | ✓ | ✓ | ✓ | 0.9692 |
| 08 | softui | settings | 86.3% | #E4E8F0, #ECF0F4, #E0E8F0 | ✓ | ✓ | ✓ | 0.9866 |
| 08 | softui | hub | 88.6% | #ECF0F4, #3880F4 | ✓ | ✓ | ✓ | 0.9892 |
| 08 | softui | drawer | 91.2% | #686C6C, #ECF0F4, #3880F4 | ✓ | ✓ | ✓ | 0.9885 |
| 08 | softui | oauth | 90.0% | #ECF0F4, #3880F4 | ✓ | ✓ | ✓ | 0.9935 |
| 08 | softui | landscape | 89.9% | #ECF0F4, #3880F4, #F0F4F8 | ✓ | ✓ | ✓ | 0.982 |
| 09 | oled | chat | 94.5% | #000000, #101014, #20C45C | ✓ | ✓ | ✓ | 0.9973 |
| 09 | oled | engine | 92.9% | #101014, #000000, #000804 | ✓ | ✓ | ✓ | 0.9934 |
| 09 | oled | settings | 91.8% | #080808, #101014, #000000 | ✓ | ✓ | ✓ | 0.9912 |
| 09 | oled | hub | 95.0% | #000000, #101014, #000804 | ✓ | ✓ | ✓ | 0.9985 |
| 09 | oled | drawer | 95.5% | #000000, #101014, #20C45C | ✓ | ✓ | ✓ | 0.9914 |
| 09 | oled | oauth | 94.6% | #000000, #101014, #20C45C | ✓ | ✓ | ✓ | 0.9785 |
| 09 | oled | landscape | 93.7% | #000000, #101014, #20C45C | ✓ | ✓ | ✓ | 0.9974 |
| 10 | hero | chat | 90.2% | #F8F8FC, #FCFCFC, #FC5420 | ✓ | ✓ | ✓ | 0.0763 |
| 10 | hero | engine | 78.1% | #FCFCFC, #F8F8FC, #F4F8FC | ✓ | ✓ | ✓ | 0.3272 |
| 10 | hero | settings | 82.0% | #FCFCFC, #F4F8FC, #ECF4FC | ✓ | ✓ | ✓ | 0.1929 |
| 10 | hero | hub | 89.3% | #F8F8FC, #FCFCFC, #F4F8FC | ✓ | ✓ | ✓ | 0.0496 |
| 10 | hero | drawer | 93.2% | #707070, #FCFCFC, #FC5420 | ✓ | ✓ | ✓ | 0.4983 |
| 10 | hero | oauth | 94.3% | #F8F8FC, #FCFCFC, #FC5420 | ✓ | ✓ | ✓ | 0.733 |
| 10 | hero | landscape | 92.1% | #F8F8FC, #FCFCFC, #FC5420 | ✓ | ✓ | ✓ | 0.1183 |
| 11 | feature | chat | 91.7% | #F8F4F0, #FCFCFC, #F49C08 | ✓ | ✓ | ✓ | 0.079 |
| 11 | feature | engine | 88.5% | #FCFCFC, #F8F4F0, #FCF8E8 | ✓ | ✓ | ✓ | 0.3224 |
| 11 | feature | settings | 90.9% | #FCFCFC, #F8F4F0, #FCF8E8 | ✓ | ✓ | ✓ | 0.0694 |
| 11 | feature | hub | 90.6% | #F8F4F0, #FCFCFC, #F8F4EC | ✓ | ✓ | ✓ | 0.0571 |
| 11 | feature | drawer | 89.3% | #706C6C, #FCFCFC, #E8E8E8 | ✓ | ✓ | ✓ | 0.4994 |
| 11 | feature | oauth | 93.1% | #F8F4F0, #FCFCFC, #F49C08 | ✓ | ✓ | ✓ | 0.7357 |
| 11 | feature | landscape | 92.4% | #F8F4F0, #FCFCFC, #F49C08 | ✓ | ✓ | ✓ | 0.1211 |
| 12 | story | chat | 93.8% | #F8F4F0, #FCFCFC, #C05420 | ✓ | ✓ | ✓ | 0.9084 |
| 12 | story | engine | 91.0% | #FCFCFC, #F8F4F0, #FCF4EC | ✓ | ✓ | ✓ | 0.4774 |
| 12 | story | settings | 91.5% | #FCFCFC, #F8F4F0, #FCF4EC | ✓ | ✓ | ✓ | 0.3306 |
| 12 | story | hub | 94.3% | #F8F4F0, #FCFCFC, #F4F0EC | ✓ | ✓ | ✓ | 0.9214 |
| 12 | story | drawer | 96.1% | #706C6C, #FCFCFC, #C05420 | ✓ | ✓ | ✓ | 0.4856 |
| 12 | story | oauth | 95.8% | #F8F4F0, #FCFCFC, #C05420 | ✓ | ✓ | ✓ | 0.7317 |
| 12 | story | landscape | 93.7% | #F8F4F0, #FCFCFC, #C05420 | ✓ | ✓ | ✓ | 0.9473 |
| 13 | executive | chat | 92.5% | #F8F8F8, #FCFCFC, #049468 | ✓ | ✓ | ✓ | 0.0509 |
| 13 | executive | engine | 90.9% | #FCFCFC, #F8F8F8, #F4F4F4 | ✓ | ✓ | ✓ | 0.1106 |
| 13 | executive | settings | 90.6% | #FCFCFC, #F8F8F8, #ECFCF4 | ✓ | ✓ | ✓ | 0.0699 |
| 13 | executive | hub | 94.2% | #F8F8F8, #FCFCFC, #F4F8F8 | ✓ | ✓ | ✓ | 0.0223 |
| 13 | executive | drawer | 96.1% | #707070, #FCFCFC, #049468 | ✓ | ✓ | ✓ | 0.4916 |
| 13 | executive | oauth | 94.5% | #F8F8F8, #FCFCFC, #049468 | ✓ | ✓ | ✓ | 0.7312 |
| 13 | executive | landscape | 92.7% | #F8F8F8, #FCFCFC, #049468 | ✓ | ✓ | ✓ | 0.0681 |
| 14 | dense | chat | 96.2% | #0C1014, #141820, #00D0FC | ✓ | ✓ | ✓ | 0.9999 |
| 14 | dense | engine | 93.8% | #141820, #0C1014, #30343C | ✓ | ✓ | ✓ | 0.9999 |
| 14 | dense | settings | 92.9% | #141820, #0C1014, #10303C | ✓ | ✓ | ✓ | 0.9999 |
| 14 | dense | hub | 96.5% | #0C1014, #141820, #00D0FC | ✓ | ✓ | ✓ | 0.9999 |
| 14 | dense | drawer | 97.7% | #040808, #141820, #00D0FC | ✓ | ✓ | ✓ | 0.9999 |
| 14 | dense | oauth | 97.6% | #0C1014, #141820, #00D0FC | ✓ | ✓ | ✓ | 0.9999 |
| 14 | dense | landscape | 96.6% | #0C1014, #141820, #00D0FC | ✓ | ✓ | ✓ | 0.9999 |
| 15 | organic | chat | 90.4% | #F4F4F0, #FCFCFC, #606C38 | ✓ | ✓ | ✓ | 0.9992 |
| 15 | organic | engine | 80.5% | #FCFCFC, #F4F4F0, #F0F4F0 | ✓ | ✓ | ✓ | 0.5512 |
| 15 | organic | settings | 84.3% | #F0F4EC, #FCFCFC, #F4F4F0 | ✓ | ✓ | ✓ | 0.4357 |
| 15 | organic | hub | 90.6% | #F4F4F0, #FCFCFC, #F0F4F0 | ✓ | ✓ | ✓ | 0.9286 |
| 15 | organic | drawer | 89.0% | #6C6C6C, #ECF0EC, #FCFCFC | ✓ | ✓ | ✓ | 0.8311 |
| 15 | organic | oauth | 91.9% | #F4F4F0, #FCFCFC, #F0F4F0 | ✓ | ✓ | ✓ | 0.999 |
| 15 | organic | landscape | 91.8% | #F4F4F0, #FCFCFC, #606C38 | ✓ | ✓ | ✓ | 0.999 |
| 16 | memphis | chat | 95.4% | #F8F8F4, #FCFCFC, #FC68B4 | ✓ | ✓ | ✓ | 0.3831 |
| 16 | memphis | engine | 93.6% | #FCFCFC, #F8F8F4, #000000 | ✓ | ✓ | ✓ | 0.3741 |
| 16 | memphis | settings | 93.6% | #FCF0F4, #FCFCFC, #F8F8F4 | ✓ | ✓ | ✓ | 0.2834 |
| 16 | memphis | hub | 96.2% | #F8F8F4, #FCFCFC, #000000 | ✓ | ✓ | ✓ | 0.0251 |
| 16 | memphis | drawer | 97.0% | #70706C, #FCFCFC, #000000 | ✓ | ✓ | ✓ | 0.5092 |
| 16 | memphis | oauth | 97.8% | #F8F8F4, #FCFCFC, #FC68B4 | ✓ | ✓ | ✓ | 0.7415 |
| 16 | memphis | landscape | 95.9% | #F8F8F4, #FCFCFC, #FC68B4 | ✓ | ✓ | ✓ | 0.3423 |
| 17 | vaporwave | chat | 49.4% | #201034, #241044, #FC70CC | ✓ | ✓ | ✓ | 0.9973 |
| 17 | vaporwave | engine | 71.9% | #201034, #1C0C30, #00CCFC | ✓ | ✓ | ✓ | 0.9941 |
| 17 | vaporwave | settings | 78.2% | #24103C, #201034, #442054 | ✓ | ✓ | ✓ | 0.9871 |
| 17 | vaporwave | hub | 53.2% | #201034, #241044, #241048 | ✓ | ✓ | ✓ | 0.9986 |
| 17 | vaporwave | drawer | 89.9% | #201034, #0C0414, #0C0418 | ✓ | ✓ | ✓ | 0.9918 |
| 17 | vaporwave | oauth | 53.1% | #201034, #1C0C34, #180C2C | ✓ | ✓ | ✓ | 0.9834 |
| 17 | vaporwave | landscape | 56.0% | #201034, #1C0C34, #FC70CC | ✓ | ✓ | ✓ | 0.9973 |
| 18 | aurora | chat | 86.7% | #080814, #0C1420, #00F4A0 | ✓ | ✓ | ✓ | 0.9973 |
| 18 | aurora | engine | 65.3% | #0C1420, #0C1424, #080814 | ✓ | ✓ | ✓ | 0.9928 |
| 18 | aurora | settings | 76.7% | #0C101C, #0C1420, #083030 | ✓ | ✓ | ✓ | 0.9879 |
| 18 | aurora | hub | 85.4% | #080814, #0C1420, #080C14 | ✓ | ✓ | ✓ | 0.9985 |
| 18 | aurora | drawer | 86.8% | #040408, #0C1020, #101424 | ✓ | ✓ | ✓ | 0.9934 |
| 18 | aurora | oauth | 85.5% | #080814, #0C1420, #080C14 | ✓ | ✓ | ✓ | 0.9794 |
| 18 | aurora | landscape | 87.1% | #080814, #0C1420, #00F4A0 | ✓ | ✓ | ✓ | 0.9975 |
| 19 | brutalism | chat | 97.4% | #F4F4EC, #FCFCFC, #0000FC | ✓ | ✓ | ✓ | 0.9993 |
| 19 | brutalism | engine | 96.3% | #FCFCFC, #F4F4EC, #000000 | ✓ | ✓ | ✓ | 0.5731 |
| 19 | brutalism | settings | 92.4% | #E8E8E0, #FCFCFC, #F4F4EC | ✓ | ✓ | ✓ | 0.4466 |
| 19 | brutalism | hub | 97.7% | #F4F4EC, #FCFCFC, #000000 | ✓ | ✓ | ✓ | 0.9271 |
| 19 | brutalism | drawer | 98.1% | #6C6C68, #FCFCFC, #000000 | ✓ | ✓ | ✓ | 0.5098 |
| 19 | brutalism | oauth | 98.7% | #F4F4EC, #FCFCFC, #0000FC | ✓ | ✓ | ✓ | 0.7408 |
| 19 | brutalism | landscape | 97.5% | #F4F4EC, #FCFCFC, #0000FC | ✓ | ✓ | ✓ | 0.9993 |
| 20 | skeuomorphic | chat | 87.8% | #382010, #482C18, #D4AC34 | ✓ | ✓ | ✓ | 0.9999 |
| 20 | skeuomorphic | engine | 71.8% | #482C18, #382010, #342010 | ✓ | ✓ | ✓ | 0.9999 |
| 20 | skeuomorphic | settings | 81.0% | #2C180C, #482C18, #382010 | ✓ | ✓ | ✓ | 0.9999 |
| 20 | skeuomorphic | hub | 85.4% | #382010, #482C18, #342010 | ✓ | ✓ | ✓ | 0.9999 |
| 20 | skeuomorphic | drawer | 88.0% | #181008, #482C18, #5C3820 | ✓ | ✓ | ✓ | 0.9981 |
| 20 | skeuomorphic | oauth | 88.8% | #382010, #482C18, #D4AC34 | ✓ | ✓ | ✓ | 0.999 |
| 20 | skeuomorphic | landscape | 89.6% | #382010, #482C18, #D4AC34 | ✓ | ✓ | ✓ | 0.9999 |
| 21 | pipoc | chat | 92.6% | #F8F8F4, #FCFCFC, #D87454 | ✓ | ✓ | ✓ | 0.1643 |
| 21 | pipoc | engine | 90.1% | #FCFCFC, #F8F8F4, #F4F4F0 | ✓ | ✓ | ✓ | 0.445 |
| 21 | pipoc | settings | 91.0% | #F0ECE4, #FCFCFC, #F8F8F4 | ✓ | ✓ | ✓ | 0.202 |
| 21 | pipoc | hub | 93.2% | #F8F8F4, #FCFCFC, #F4F4F0 | ✓ | ✓ | ✗ | 0.1885 |
| 21 | pipoc | drawer | 94.7% | #70706C, #F8F8F4, #FCFCFC | ✓ | ✓ | ✓ | 0.4976 |
| 21 | pipoc | oauth | 95.9% | #F8F8F4, #FCFCFC, #D87454 | ✓ | ✓ | ✓ | 0.7321 |
| 21 | pipoc | landscape | 92.9% | #F8F8F4, #FCFCFC, #D87454 | ✓ | ✓ | ✓ | 0.1614 |
| 22 | pipog | chat | 94.4% | #202020, #1C1C1C, #FCFCFC | ✓ | ✓ | ✓ | 0.9992 |
| 22 | pipog | engine | 92.8% | #1C1C1C, #202020, #181818 | ✓ | ✓ | ✓ | 0.9876 |
| 22 | pipog | settings | 92.4% | #141414, #1C1C1C, #202020 | ✓ | ✓ | ✓ | 0.9999 |
| 22 | pipog | hub | 95.4% | #202020, #1C1C1C, #181818 | ✓ | ✓ | ✓ | 0.9999 |
| 22 | pipog | drawer | 96.5% | #0C0C0C, #1C1C1C, #FCFCFC | ✓ | ✓ | ✓ | 0.9981 |
| 22 | pipog | oauth | 96.5% | #202020, #1C1C1C, #FCFCFC | ✓ | ✓ | ✓ | 0.999 |
| 22 | pipog | landscape | 95.2% | #202020, #1C1C1C, #FCFCFC | ✓ | ✓ | ✓ | 0.9874 |

## 汇总

| 套 | 主题 | 覆盖率中位 | canvas 命中 | pane 命中 | accent 命中 | 视图数 |
|---|---|---|---|---|---|---|
| 01 | bento | 92.1% | 7/7 | 7/7 | 7/7 | 7 |
| 02 | swiss | 96.4% | 7/7 | 7/7 | 7/7 | 7 |
| 03 | glass | 38.6% | 7/7 | 7/7 | 7/7 | 7 |
| 04 | neubrutalism | 95.2% | 7/7 | 7/7 | 7/7 | 7 |
| 05 | exaggerated | 95.6% | 7/7 | 7/7 | 7/7 | 7 |
| 06 | flat | 95.5% | 7/7 | 7/7 | 7/7 | 7 |
| 07 | dimensional | 89.9% | 7/7 | 7/7 | 7/7 | 7 |
| 08 | softui | 89.3% | 7/7 | 7/7 | 7/7 | 7 |
| 09 | oled | 94.5% | 7/7 | 7/7 | 7/7 | 7 |
| 10 | hero | 90.2% | 7/7 | 7/7 | 7/7 | 7 |
| 11 | feature | 90.9% | 7/7 | 7/7 | 7/7 | 7 |
| 12 | story | 93.8% | 7/7 | 7/7 | 7/7 | 7 |
| 13 | executive | 92.7% | 7/7 | 7/7 | 7/7 | 7 |
| 14 | dense | 96.5% | 7/7 | 7/7 | 7/7 | 7 |
| 15 | organic | 90.4% | 7/7 | 7/7 | 7/7 | 7 |
| 16 | memphis | 95.9% | 7/7 | 7/7 | 7/7 | 7 |
| 17 | vaporwave | 56.0% | 7/7 | 7/7 | 7/7 | 7 |
| 18 | aurora | 85.5% | 7/7 | 7/7 | 7/7 | 7 |
| 19 | brutalism | 97.5% | 7/7 | 7/7 | 7/7 | 7 |
| 20 | skeuomorphic | 87.8% | 7/7 | 7/7 | 7/7 | 7 |
| 21 | pipoc | 92.9% | 7/7 | 7/7 | 6/7 | 7 |
| 22 | pipog | 95.2% | 7/7 | 7/7 | 7/7 | 7 |

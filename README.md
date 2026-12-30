# Minar Vision Lab

**Astra 实验记录** · [历次结果与复算入口](previous/README.md) · [Opus 复测指南](OPUS.md) · [最新两轮答卷](data/answers/)

本仓库现有的模型读图成绩来自 **Astra** 会话。名称按实验时的会话标注，未独立核验具体服务端版本或各子智能体的后端。程序还原像素、索引回查与预算估算单列。**Opus 尚未复测**，现在没有跨模型排名。

在同一张图里放更多文字，模型还能读对多少？我们从字形粘连、双层叠色和偏移开始，又测试了底纹、倾角、索引、行距、画布及白边。下方两轮只用单层合成样本。灵感来自 [wdsewdser-bit/minar](https://github.com/wdsewdser-bit/minar)。这是独立实验，未使用上游题库。

[下载离线复核页](https://github.com/KKBK-233/Minar-Vision-Lab/raw/refs/heads/main/tools/Minar-review.html) · [实验方法](METHODS.md) · [原始答卷](data/answers/) · [盲测说明](BLIND.md) · [画布与白边](previous/canvas/)

**想用相同画布多放两行，可先试 [优化 52 行](examples/fit52.png)。** 追加盲测共比较了 864 个格子。优化版比原 52 行方案多判对 131 个样式，9 页都得到改善。

主试验中，画布、字符、字号和每页容量相同时，动态 50 行比固定 11 px 行距多判对了 71 个样式，提升 6.16 个百分点。放进 68 行能多写 36% 的字段，但能正确分类的字段数估计反而减少。若要无损还原八位随机串，目前各方案的整串正确率都偏低。

## 同一画布，六种排法

图像均为 364 × 603 px。横向步长 6 px，使用同一套 Cascadia Mono 字模。黑色、紫色各有直立和右倾 18° 两种状态。页头带图例，0 和 1 有单独颜色提示。每个位置只有一份文字。没有叠加第二层内容。

每份内容的前 50 行相同，6 位读者交叉分配 12 份内容，共 72 张图。各列只比较共同题。每行有 6 格，每格有 8 个大小写混合的字母或数字。样式全对和内容全对分开统计。

| 排版与样图 | 每页字段 | 样式正确 / 1,152 | 整行样式全对 / 192 | 字符正确 / 768 | 整串全对 / 96 |
|---|---:|---:|---:|---:|---:|
| [固定 11 px](examples/fixed.png) | 300 | 82.4% | 41.7% | 68.8% | 18.8% |
| [动态 50 行](examples/dynamic.png) | 300 | **88.5%** | **53.6%** | **74.5%** | **25.0%** |
| [52 行，首行 y = 47](examples/offset.png) | 312 | 79.6% | 50.5% | 64.7% | 20.8% |
| [52 行，首行 y = 48](examples/three.png) | 312 | 73.1% | 19.8% | 56.4% | 5.2% |
| [64 px 七行，共 60 行](examples/seven.png) | 360 | 69.3% | 19.3% | 57.3% | 11.5% |
| [32 px 四行，共 68 行](examples/four.png) | 408 | 56.4% | 6.8% | 31.5% | 2.1% |

以来源页为单位配对重抽样，动态相对固定的样式增益 95% 区间为 +2.08 到 +9.90 个百分点。整串差值为 +6.25 个百分点，区间为 −3.13 到 +14.58。区间仅描述本批页面波动。同一模型的不同会话可能共享偏差。

[各项分子与分母](reports/summary.csv) · [逐页得分](reports/pages.csv) · [配对差值](reports/effects.csv) · [按区域外推的每页正确样式数](reports/estimated.csv)

## 整体上移 1 px，哪些行变了？

以下两幅图只有正文与行号的纵坐标相差 1 px，行距均为 11、10、11 px 循环。两种排法均无笔画像素冲突。点开图片可看原始尺寸。

| 首行 y = 48 | 首行 y = 47 |
|---|---|
| ![52 行原排版](examples/three.png) | ![同页正文上移 1 像素](examples/offset.png) |

| 三行内的位置 | 原版样式正确率 | 上移后样式正确率 | 上移后整串全对 |
|---|---:|---:|---:|
| 第一行 | 75.3% | 93.8% | 12 / 33 |
| 第二行 | 78.5% | **51.8%** | **0 / 34** |
| 第三行 | 65.1% | 94.6% | 8 / 29 |

整行六格样式全对的题数从 38 增至 97，提升集中在首尾两行。中间一行反而更难读。若用样式区分正文和可回查的 ID，应优先考察重要字段所在行的成绩。

在上移版的第二行中，若同列上下两格与中间格主色相同，中间格的主色判对 75/82（91.5%）。若上下都与它异色，只判对 49/89（55.1%）。倾斜判断也有类似差距，分别为 85/103 和 48/95。这是事后分组，下一轮可以固定中间格和位置，只随机改变上下两格，单独验证邻居的作用。

[按周期拆分](reports/cycles.csv) · [上下行分组](reports/neighbors.csv) · [统计口径](METHODS.md)

## 追加盲测，保留 52 行，重新选择纵坐标

使用过去的位置扫描曲线，给 52 行逐行选择 y 坐标。限制行距为 10 至 13 px，给 10 px 间隔一个小惩罚。新方案 `fit52` 在正文中段频繁经过 y 除以 32 余 1、12、22 的位置，首尾则用不同间距填满画布。算法与位置在追加盲测前确定。

另用 9 份新内容、3 位新读者，共 27 张图。只在本轮内部作配对比较。

| 排版与样图 | 每页字段 | 共同格样式正确 | 整行样式全对 | 字符正确 | 八位整串全对 |
|---|---:|---:|---:|---:|---:|
| [动态 50 行](examples/dynamic.png) | 300 | 772/864 · 89.4% | 87/144 · 60.4% | 450/576 · 78.1% | 21/72 · 29.2% |
| [原 52 行，y = 48](examples/three.png) | 312 | 637/864 · 73.7% | 23/144 · 16.0% | 296/576 · 51.4% | 6/72 · 8.3% |
| [优化 52 行](examples/fit52.png) | 312 | **768/864 · 88.9%** | 85/144 · 59.0% | 430/576 · 74.7% | 20/72 · 27.8% |

- **同为 52 行**，优化版在 9 份内容的样式判断上全部胜出，提升 15.16 个百分点，按页重抽样的 95% 区间为 +11.11 至 +19.33。字符正确率提升 23.26 个百分点。
- **和动态 50 行相比**，优化版多装 12 个字段（+4%），共同格样式正确率相差 −0.46 个百分点，区间为 −5.09 至 +4.05。样本尚不足以确认等效。新增 2 行的样式判对 108/108，未测这两行的原文转录。
- 分区外推后，动态 50 行每页预计判对 268.06 个样式，优化 52 行为 278.67。差值 +10.61 格的区间为 −3.62 至 +24.15。按容量看，优化 52 行值得复测。按精确转录看，动态 50 行仍是有用的基准。

[追加汇总](reports/fit-summary.csv) · [逐页得分](reports/fit-pages.csv) · [配对差值](reports/fit-effects.csv) · [每页估计](reports/fit-estimated.csv) · [相邻行分组](reports/fit-neighbors.csv)

## 自己跑一次

主试验与追加试验使用 Python 3.12 标准库。以下命令在仓库根目录运行。先重算现有答卷，再用自己的模型做盲读。复核网页含完整真值，盲读前不要让读者接触网页或仓库。

```sh
python score.py
python followup.py score
python diagnostics.py
python neighbors.py
python -m unittest
python make_kit.py
```

把生成的 `build/Minar-blind-kit.zip` 解压。每位读者只拿一个子目录。主试验 R1 至 R6 各 12 页，追加试验 F1 至 F3 各 9 页。答卷另存后，按 [METHODS.md](METHODS.md) 重新评分。欢迎提交不同模型和图像输入方式的复测结果，请保留来源页、输入尺寸、提示与原始答卷。

如果要排自己的内容，每行先写六个类别字母，再用空格分开六个字段。每个字段为 1 至 8 个 ASCII 字母或数字。示例见 [50 行输入](examples/input50.txt) 和 [52 行输入](examples/input.txt)。命令行拒绝覆盖已有图片。完全由 0 和 1 组成的字段可能丢失主色信息。

```sh
python layout.py examples/input50.txt sample50.png --plan dynamic
python layout.py examples/input.txt sample52.png --plan fit52
python viewer.py
```

打开 [Minar-review.html](tools/Minar-review.html) 的本地副本可逐题定位、切换排版并导出原图。用 `VERIFY_ALL=1 python -m unittest` 校验全部原图。可选的 `node tools/check-viewer.cjs` 检查复核页能否逐像素重建 99 张图。

## 历次试验

[完整实验索引](previous/README.md) 包含每轮题型、结果、原始记录和复算范围。早期三层试读只有当时的汇总，单独标明。

- [初次试读与字母表](previous/vision-test/) · [叠色与三层](previous/pilots/) · [18 色初筛](previous/palette/) · [字号与颜色](previous/size-color/)
- [双层去黑色](previous/two-inks/) · [C 组混色、偏移与连续行](previous/c-study/RESULTS.md) · [错字表](previous/c-study/mistakes.csv)
- [连续排版与日志](previous/compact/) · [隔行底色与 ID 宽度](previous/rows/) · [倾角与索引](previous/angles/) · [四态识别](previous/four-states/)

- [位置、行距与合成日志](previous/phase/) · [单层实验图](reports/Minar-single-result.png)
- [画布尺寸与白边对照](previous/canvas/) · [重算历史成绩](previous/README.md#复算位置与画布两轮)
- [离线排版工具](tools/Minar-single-lab.html) 和 [白边试验工具](tools/Minar-padding.html) 下载后在浏览器打开。两者对应历史实验。

![三种画布的周期对照](reports/Minar-canvas.png)

## 结果能说明什么

实验记录模型读图行为。实际服务端版本、输入预处理、视觉 token 用量和计费均未核实。结果不足以断定内部切块方式，也不能推算其他模型或自然语言的压缩收益。字模来自 Cascadia Mono，[SIL OFL 字体许可](data/Cascadia-license.txt)仅适用于相关字体材料。

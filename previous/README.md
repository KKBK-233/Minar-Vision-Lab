# Astra 实验索引

本目录的模型读图结果均按本次实验的会话名称标为 **Astra**。服务端的具体模型版本、平台图像预处理、实际 token 用量和账单均未独立核验。程序解码、投票、索引回查、成本估算与模型直接读图分开报告。

[返回项目](../README.md) · [Opus 复测指南](../OPUS.md) · [新模型记录模板](../runs/TEMPLATE.md)

另见 [Opus 5.6 与 Astra 的 27 张追加题对照](../runs/opus-5.6/)、[Astra 英文题](../studies/english/)、[4×8 字母表对照](../studies/alphabet/)和[画布周期再分析](../studies/period/)。Opus 周期题待测。

各阶段抽样、题目和评分单位不同。请在同一批次、同一指标上比较，勿把各行相加得到总体正确率。

## 按实验顺序查找

| 阶段 | 研究问题 | Astra 的一项观察 | 核对材料 |
|---|---|---|---|
| 01 [字形粘连和色块](vision-test/) | 紧排时还能抄对多少？ | 第一张试读图的 8×14 黑字整串 12/12，6×14 黑字 6/12。各列内容不同 | [四张试读的转录与重算](vision-test/pilot/) |
| 02 [叠放、换色和三层](pilots/) | 中间层是否更难读？ | 轮换位置后上、中、下层分别为 40.0%、8.8%、36.8% | [当时汇总和样图](pilots/README.md)，无逐字答卷 |
| 03 [18 色筛选](palette/) | 黑色与另一层并用 | 复测藏青、栗红、靛紫的彩层各对 169、156、152 个字符，每种 288 个 | [初筛](palette/r.csv) · [复测](palette/f.csv) |
| 04 [多 1 px 与颜色](size-color/) | 8×14 变为 9×15 | 同位两层都对从 201/576 变成 219/576。分开显示为 568/576 | [字号](size-color/results.csv) · [颜色](size-color/paired-colors.csv) |
| 05 [黑色、栗红和藏青](two-inks/) | 抛弃黑色、改变交点配色 | A、B、C 同位双字各对 234、246、234 个，每组 576 个。C 组程序解码另计 | [盲读](two-inks/summary.csv) · [程序核对](two-inks/decode.csv) |
| 06 [C 组混色与偏移](c-study/) | 混色表、拆分样例、60 格偏移、连续行和易混数字 | 右移 2 px 时下移量从 3 改到 8 px，同位双字由 251/768 升至 627/768。行距成本需另算 | [七批结论](c-study/RESULTS.md) · [扫描](c-study/grid.csv) · [错字](c-study/mistakes.csv) |
| 07 [紧排和日志](compact/) | 把 ID 单独放宽 | G 批统一 6×11、统一 7×12、同行放宽 ID，整条各对 17、28、29 条，每组 36 条 | [随机串](compact/summary.csv) · [日志](compact/log_summary.csv) |
| 08 [隔行底色与字段宽度](rows/) | 对抗串行、按 ID 查日志 | 隔行底色的收益未稳定复现。Q 批 6×11、放宽 ID、紧凑文本检索各对 111、123、144 题，每组 144 题 | [转录](rows/results.csv) · [检索](rows/q_results.csv) |
| 09 [倾角、标记和行号索引](angles/) | 区分定位与精确转录 | S 批 6×11，18°、紫色、紫色加 18° 定位各对 196、209、209 题，每组 216 题 | [ID 抄写](angles/totals.csv) · [定位](angles/dense_summary.csv) · [索引](angles/extra.csv) |
| 10 [同页四态](four-states/) | 左右六格同时判断与位置复测 | 整行任务逐格 4,428/5,184。单独询问指定格 733/864 | [分类](four-states/summary.csv) · [位置](four-states/position_summary.csv) |
| 11 [单层、行距与周期](phase/) | 位置扫描、直立四色、合成日志与回查 | 原版与组合版的八位随机串由 35/192 升至 91/192。组合同时改变多项因素 | [主表](phase/results.csv) · [日志](phase/log_results.csv) · [回查](phase/lookup_method.csv) |
| 12 [画布、白边与主动填充](canvas/) | 固定像素和按画布缩放的周期 | 小图和大图留页预测更支持固定周期。上方扩 4 px，全页样式 85% 到 86%，改善未稳定 | [尺寸](canvas/A_signals.csv) · [边缘](canvas/B_method.csv) · [填充](canvas/C_effects.csv) |
| 13 [同画布排版](../METHODS.md) | 从 50 行压到 52、60、68 行 | 固定与动态 50 行样式各对 949、1,020 格，每组 1,152 格 | [主表](../reports/summary.csv) · [邻行](../reports/neighbors.csv) |
| 14 [优化 52 行](../METHODS.md#追加试验与探索性统计) | 在新内容上逐行选位置 | 原 52 行与优化 52 行由 637/864 变成 768/864。动态 50 行为 772/864 | [主表](../reports/fit-summary.csv) · [差值](../reports/fit-effects.csv) |

## 哪些可以复测

- 01 包含 4 张试读图及转录。另有 13 张预留跨模型配对图，未将空题计作模型成绩。02 只有早期原图和当时的汇总，没有补写缺失的盲答。
- 03 至 05 直接保留原始输入 PNG、转录和真值。06 通过 `node replay.cjs` 重建 33 张题图并校验 RGB。
- 07 至 10 的原始答卷按原文件名收入每轮的 answers.json。各自的 README 提供重算、重绘和题单说明。四轮共 402 张 PNG，另有 6 份文本对照。重绘依赖 Node.js 和 sharp，已用 Node.js 24、sharp 0.35.6 验证。
- 11 与 12 从种子重建题单和输入，保留原始 .ans 及汇总表。13 和 14 在根目录运行 `python make_kit.py` 可生成独立的 99 张图盲测包。只有这两轮的题单适合根目录的 `compare.py`。
- 本仓库按研究内容收录结果。可重建的中间明细、排版草图及重复格式的报告未逐份复制。原始像素可以核验，模型回答本身可能随运行而变化。

## 复算位置与画布两轮

[单层对照图](../reports/Minar-single-result.png) · [画布对照图](../reports/Minar-canvas.png)

| 目录 | 研究问题 | 输入版本数 | 读者会话 |
|---|---|---:|---:|
| [phase](phase/) | 位置扫描、动态行距、样式、日志、行号回查 | 204 张图和 12 份文本 | 15 |
| [canvas](canvas/) | 不同尺寸、白边、主动填充 | 108 张图 | 9 |

## 重算这两个目录

建议在仓库副本内使用 Python 3.12 和 NumPy。下面的命令在仓库根目录执行，无需调用外部模型，会重新生成题单、真值和统计表。生成中间文件时会更新相应目录下的同名文件。

```sh
cd previous/phase
python scan.py
python learn.py
python confirm.py
python test_check.py
python grade.py
python breakdown.py
python logs.py
python grade_logs.py
python lookup.py
python grade_lookup.py
cd ../canvas
cp ../phase/scan_cells.csv .
python create.py
python reference.py
python score.py
python split.py
python changes.py
```

第一次生成历史 PNG 需要 Node.js 和 sharp。两个目录的 README 末尾各自提供完整命令，请先运行 phase，再运行 canvas。生成图表和 PDF 是可选步骤。主项目在仓库根目录，最新的周期排版实验只依赖 Python 标准库。

原始答卷为各目录的 .ans 文件。每次试验都用未继承实验者对话的新会话。读者可能共享模型和处理路径。答卷展示行为结果，无法据此识别模型内部实现或核实账单。

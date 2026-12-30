# Minar 单层视觉压缩实验

> **Astra** · 现有盲答按实验会话标注，具体后端版本未独立核验。[Opus 复测指南](../../OPUS.md)，尚无 Opus 成绩。

2026-12-29。查看[对照图](../../reports/Minar-single-result.png)，或打开 [Minar-single-lab.html](../../tools/Minar-single-lab.html) 在本地编辑和导出。命令行工具见 lab-quickstart.md。所有题目为合成样本。实验未发送或改动 Minar 仓库中的数据。没有使用项目题库。

本报告的“原版”指此前实验采用的 6 × 11、黑紫直斜四态排版。旧版在上一批题的整行任务中逐格正确率为 4,428 / 5,184，本批以新题重测的 1,417 / 1,728 为基准。两批的问题和样本不同。无法独立核对服务端 Astra 的具体版本，也未测模型内部 token 或账单。

## 控制变量

仅一个内容层，所有图片 364 × 603，白底单次书写，没有第二份偏移文字、缩放或斜向叠字。头部含四种状态的示例。字体来自原实验的 Cascadia Mono 字模，许可证见 Cascadia-license.txt。每个字符横向推进 6 像素。0 为红色，1 为蓝色。每行六个字段，每个八位，除位置校准为五列外均有 50 行。渲染程序会检查笔画越界和重叠。

| 代号 | 字体样式 | 行距 | 行号 |
|---|---|---|---|
| base | A 黑直 B 黑斜 C 紫直 D 紫斜 | 11 px | 001 至 050 |
| position | 同 base | 10 至 13 px | 同上 |
| inks | 黑绿紫橙全部直立 | 11 px | 同上 |
| combined | 同 inks | 10 至 13 px | 同上 |
| prefix | 同 combined | 10 至 13 px | 百位的 0 替换为第 4 列的状态字母 |

base、position 的 B、D 使用 18° 向右的整数像素剪切。inks、combined 的 B、D 同时改变了形状与颜色，不能拆开解释。视觉上始终只有一个字符串。字母、数字、列间距、页头例子、行号占用和图像面积保持不变。prefix 仅在最后的寻行试验使用，仅重复已有的事件类别。

## 答卷如何产生

共 15 个新建的子智能体会话，分 3、6、3、3 四组。每组人员只读该组的输入，没有继承主对话。分组内一人不看同一内容的两个版本，也不接收逐题反馈。题图按编号提供，不给答案或预期趋势。图例和格式差异肉眼可见。每页每版本由一名读者作答，并非多人投票。同一读者连续看多图，熟悉程度与图例切换可能影响分数。日志和索引是探索性追加试验，各用新页。

以下是任务约束和答题格式的等价说明。只看指定题单及原尺寸图，可目视复核。不得使用放大、裁图、像素解析、外部 OCR 或答案数据。可以检查自己答卷的格式。文本对照允许直接读取指定纯文本。判分使用提交时的最终答卷。解压目录包含真值，复测务必只给新读者分配到的输入和题单。

- 位置扫描用 scan1.txt 到 scan3.txt。每行页号后是 20 个行号。读每个指定行的 5 个样式字母，从左至右，参照顶部示例，红 0 与蓝 1 仅辅助辨字。s1.ans 到 s3.ans 每页 20 组五字母。
- 正式对照用 test1.txt 到 test6.txt。FULL 后列出 12 个行号，COPY 后列出另外 8 个行号/列号。依次答 12 组六位样式字母和 8 个区分大小写的原串。t1.ans 到 t6.ans 为原答。行列号从 1 开始。
- 日志用 logs1.txt 到 logs3.txt，每行有输入名和问题文件。A 读指定行事件字母和 HTTP 码，B 按时间和主机找到三位行号，C 在两个给定行中返回耗时更长一行的行号，D 抄写指定行区分大小写的 ID。l1.ans 至 l3.ans 每页按 6、6、6、4 的顺序给出答案。文字版直接列出事件字母。
- 按事件查行用 find1.txt 至 find3.txt，分配 Q 开头的原图。每五行中只有一行符合题单给定事件。顶部为图例，ID 样式表示事件，部分图的行号首位还重复事件字母。输出末两位行号和三位 HTTP 码，拼成 5 位数字。q1.ans 至 q3.ans 每页十题。按页、行从原文索引验证取回的 ID。每页 ID 唯一。

## 位置扫描与固定行距表

S01 至 S16 每页各有三组偏移。47 行 × 5 列为平移预留空间。两个方向各覆盖 0 至 31 的每个整数，合计 48 张原图，没有跑遍 32 × 32 的组合。每张抽 20 行，共 4,800 次样式判断。坐标为画布左上角起算的字符串首字格左上角。scan_cells.csv 给出明细。scan_x32.csv 和 scan_y32.csv 聚合的是原始正确率，组间还可能有其他差别。

对同一页同一格的三份结果先减去该格均值，再计算 5 至 64 整数周期的频域强度。以来源页为单位打乱三种偏移和答卷的对应关系 4,000 次。x_periods.csv 与 y_periods.csv 中 p_max 在各轴内对候选周期取最大值校正。纵向 16、32 像素两个峰的 p_max 均约 0.00025。横向最强峰为 13，p_max 约 0.699。坐标、读者和页码并非完全独立，不能据此确定模型的分块结构。

每个纵向余数的得分由本组与相邻两组的合并均值按 68% 与 32% 平滑。位置评分由新扫描 70%、此前四态与移位复测 30% 合成。history.csv 只含旧的 5,184 加 2,916 条判定的阶段、行起点和正误。上轮移位复测选过高低分行，存在选样偏差。这些历史记录只用于调参。

learn.py 用动态规划选择总分高的 50 个行起点。相对固定版各行最多移动 6 px，行距限制 10 至 13 px，每个 10 px 间隔扣 0.025，每偏离原位 1 px 扣 0.001。policy.json 的 adjusted 为正式对照之前固定的共用位置表，含 12 次 10 px、29 次 11 px、3 次 12 px 与 5 次 13 px 间隔。横坐标不动。原画布高度不变。换上传方式、图像处理、字模、平台或模型都需要复测。

## 正式计分

T01 至 T24 各产生四张图。前 12 页随机混排，后 12 页保证每行四种状态都出现。所有页每种状态均有 75 格。每种版式每位读者读 4 页，两个混排条件各 2 页。先读哪套图例交叉安排。每种方案样式组共抽 288 行、1,728 格，抄写组另抽 192 串，每状态 48 串。按原串的位置逐字比较，区分大小写。整行全对要求六格类别全对，整串全对要求八个字符全对，包括大小写。

results.csv 为四方案计分，test_cells.csv、test_rows.csv、test_words.csv 为逐项原答和真值。confusions.csv 给出各类别混淆和抄写，by_reader.csv 为读者得分，mapping_checks.csv 做事后检查。即使整页 A 和 B 可能反读也不改原答。effects.csv 中的差值为 b 减 a，单位百分点。对来源页配对重抽 20,000 次，取 2.5% 和 97.5% 分位数。区间只反映这批页面的波动，未覆盖更换模型、读者或预处理方式的风险，不作多指标显著性承诺。

log_results.csv、log_details.csv、log_effects.csv 为日志计分。lookup_method.csv、lookup_details.csv、lookup_effects.csv 为按事件查行的数据。found 要求查到原 ID，exact 还要求 HTTP 码正确。每页的每五行至少有两种事件各出现一次，随机抽一个只出现一次的事件出题。题单给定搜索范围，无法代表全页无限制检索。

## 输入预算

按 [Minar 的图像估算实现](https://github.com/wdsewdser-bit/minar/blob/eab0073b8b4b61fa326555e1a55d0bb801841bee/crates/server/src/text_picture.rs) 采用的预算口径，先算 12 × 19 个 32 像素方块，乘 1.2 后向上取整，得到 274。每个版本此项相同。budget.csv 为 12 份紧凑日志和一条英文提示的 o200k_base 计数，换行使用 LF，末尾无换行。英文提示只用于演示开销。实测用中文布置多题，未测完整请求成本。该输入例子不含问题、答卷、后续检索、服务器重试和索引开销。图片包含的有效字符数、正确率和任务难度必须一起考虑。

## 复核

Git 仓库只保存生成器、必要输入、原始答卷和部分汇总。首次运行先按下方完整重建顺序生成数据和图片，再执行单独计分命令。

直接读报告、查看 CSV 和运行离线网页不需要安装依赖。另存一份压缩包副本后在解压目录运行下面的命令，脚本会更新同名派生文件。保存的答卷可重复计分。重新抽取读者不会保证相同回答。

Python 3.12，计分需要 NumPy。verify.py 还需要 Pillow，验证时直接使用原图。单独运行 render.py 仅使用标准库。

```sh
python learn.py
python test_check.py
python grade.py
python breakdown.py
python grade_logs.py
python grade_lookup.py
python verify.py
```

若要从种子重建题目和图片，下列步骤依赖 Node.js 24、sharp 0.35.6 和 Python。预算脚本可使用 tiktoken 并加载 o200k_base，或将同名字表放在目录中由脚本校验后计数。字表未打包。图表依赖 Noto Sans CJK SC，PDF 用 PyMuPDF、ReportLab 和 DejaVu Sans。摘要正文含本次观测的固定描述，替换答卷后应重审。

```sh
python scan.py
node paint.cjs scan
python learn.py
python confirm.py
python test_check.py
node paint.cjs test
python grade.py
python breakdown.py
python logs.py
node paint.cjs logimg
python grade_logs.py
python budget.py
python lookup.py
node paint.cjs lookup
python grade_lookup.py
python verify.py
node plot.cjs
node shots.cjs
node comparison.cjs
python pack_view.py
python study.py
```

单独核对图像可给任一 node paint.cjs 命令附加 --verify 参数。pixels.csv 的文件摘要用于复核当前 PNG 原件。不同 PNG 压缩实现可能产生相同 RGB 像素与不同文件摘要。

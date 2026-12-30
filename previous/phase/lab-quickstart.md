# 单层视觉编码器

无需联网，输入内容始终留在本机。每幅 PNG 固定为 364 × 603 像素，6 列、最多 50 行。每个字段只有一个字符串。没有第二层叠字，没有把真值塞进图片元数据。

## 浏览器

下载并打开 [Minar-single-lab.html](../../tools/Minar-single-lab.html)。选择随机串或合成日志，用右侧选择器切换单独调行距、单独换字色与倾角、组合版或行首重复标记版。左侧为原来黑紫直斜四态，右侧为所选方案。展开输入区，编辑文本后更新图片。保存按钮导出原尺寸 PNG。放大只供肉眼检查。

## Python 命令行

render.py 只用标准库。保持 font.json 与 policy.json 在同一目录。下列命令使用不同的输出名，已存在的文件不会被覆盖。

```sh
python render.py example.txt before.png --method base
python render.py example.txt moved.png --method position
python render.py example.txt colors.png --method inks
python render.py example.txt after.png --method combined
python render.py example_log.txt logs.png --logs
python render.py example_log.txt tags.png --logs --method prefix
```

## 输入格式

每行先写 6 个 A 至 D 的状态字母，再写 6 个由空白分隔的字段，顺序一一对应。每个字段为 1 至 8 个可见 ASCII 字符，暂不含 $ 及竖线。程序自动加行号。空行跳过。日志模式只切换标题和图例。若只有 ID 携带标记，其余列应为 A。

```text
AAABAA 15:14:05 chi-r040 /edit/75 HPG2abT8 304/3104 53571KiB
```

| 状态 | 普通模式 | 日志模式 | 原版字形 | 全部直立版 |
|---|---|---|---|---|
| A | TEXT | OK | 黑色直立 | 黑 #000000 |
| B | ID | RETRY | 黑色右倾 | 绿 #00863C |
| C | KEY | CACHE | 紫色直立 | 紫 #9400C2 |
| D | PRIORITY | ALERT | 紫色右倾 | 橙 #DB5500 |

各版本的 0 都是红色，1 都是蓝色。若某串完全由 0 和 1 组成，颜色版无法保留主色类别，应把该字段保留在外部索引，或另选字段承载类别。只读大意可用图，必须精准取回的字段可留在本地，以不可混淆的页版本与行号查原文，再校验时间、主机等上下文。

## 模型提示

请按图片顶部的四种样例判断每个字符串的类别。红 0 与蓝 1 是局部辨字提示，主色看其余字符。保持列顺序，不要自动改码或补全相似 ID。

默认组合版使用本次针对 364 × 603 图学习到的行起点，换字体、图片比例、转码或模型后应复测。原始字模来自 Cascadia Mono，随附许可证。


## 按行回查

prefix 在组合版的行号首位重写第 4 列已有的类别，A 至 D 对应同一套页头图例。行号取后两位。字段本身不变。

在离线页中选“索引示例”和“组合版加行首标记”。在“按行号回查原文”里，输入 04 可以直接取回第 4 行。输入 D04502 会同时检查目标事件 D 和状态码 502，得到 ID 2uJfCS5B。输入 D03429 则会拒绝这次查询。虽然第 3 行的状态码确实是 429，但它是 C 类。

校验类别应使用查询提出的条件。若只是让同一模型把它自己看到的事件和状态码再报一遍，整行选错仍然有可能通过。不同页会有相同的行号，实际部署需要再绑定不可混淆的页版本。这个本地示例只查当前编辑中的一页。

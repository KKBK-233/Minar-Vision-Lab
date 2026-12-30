# Minar Vision Lab

同样大小的文字图片能放下多少内容，视觉模型又能读对多少？这里用单层合成图片测试像素位置、行距与识别率的关系。灵感来自 [wdsewdser-bit/minar](https://github.com/wdsewdser-bit/minar)。这是独立实验。

## 每 32 像素排三行

在同一张 364 × 603 px 画布里，每隔 11 px 排一行可放 50 行。从 y = 48 开始循环使用 11、10、11 px 行距可放 52 行。两张样图的前 50 行文字和样式完全相同。

| 固定 11 px，50 行 | 32 px 排三行，52 行 |
|---|---|
| ![固定行距](examples/fixed.png) | ![三行循环](examples/three.png) |

[六种排版与盲测设计](METHODS.md) · [60 行样图](examples/seven.png) · [68 行样图](examples/four.png) · [盲读说明](BLIND.md)

## 快速开始

新实验只需 Python 3.12 标准库。在仓库根目录执行以下命令，分别生成一张图、重建六位读者的独立题包并运行测试。

```sh
python layout.py examples/input.txt sample.png --plan three
python experiment.py
python -m unittest
```

每行先写六个类别字母，再用空格分开六个字段。每个字段为 1 至 8 个 ASCII 字母或数字。示例见 [input.txt](examples/input.txt)。命令行拒绝覆盖已有样图。0 和 1 采用专用颜色，完全由这两个数字组成的字段可能丢失主色信息。

## 前两轮实验

- [位置、行距与合成日志](previous/phase/) · [单层实验图](reports/Minar-single-result.png)
- [画布尺寸与白边对照](previous/canvas/) · [重算历史成绩](previous/)
- [离线排版工具](tools/Minar-single-lab.html) 和 [白边试验工具](tools/Minar-padding.html) 请下载后在浏览器中打开。两者对应历史实验。

![三种画布的周期对照](reports/Minar-canvas.png)

## 适用范围

同一模型的多次会话可能共享预处理和系统偏差。样式分类不能代替原文还原。这里没有测试真实 API 账单。字模来自 Cascadia Mono，[SIL OFL 字体许可](data/Cascadia-license.txt)仅适用于相关字体材料。欢迎以新模型、不同上传路径和新样本复测，记录方法与限制。

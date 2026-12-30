# 前两轮实验

这里保存了两轮实验的生成器、盲答与必要的初始数据。所有文本都为合成数据。阅读时先看 [单层对照图](../reports/Minar-single-result.png) 和 [画布对照图](../reports/Minar-canvas.png)。

| 目录 | 研究问题 | 输入版本数 | 读者会话 |
|---|---|---:|---:|
| [phase](phase/) | 位置扫描、动态行距、样式、日志、行号回查 | 204 张图和 12 份文本 | 15 |
| [canvas](canvas/) | 不同尺寸、白边、主动填充 | 108 张图 | 9 |

## 重算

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

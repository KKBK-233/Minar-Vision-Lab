# 用 Claude 复读六列原图

本页供组织者操作。读图会话只接收分配到的一个匿名目录中的文件。仓库里有真值和历史答卷，请在无法访问仓库的空白会话里读图。不要在同一会话加入七列图片、其他版式或先前的答案。

## 生成盲读材料

在仓库根目录运行。脚本使用 Python 3.12 标准库，直接创建文件夹，不访问模型 API。

```sh
python3 studies/six-only/study.py verify
python3 studies/six-only/study.py prepare --out build/six-questions
```

1. 第一批用 `x01` 至 `x03`，第二批用 `x04` 至 `x06`。每个目录对应一个全新会话，完整复测共六个会话。每批覆盖相同的 18 张图。
2. 每个会话只给该目录内的 `guide.txt`、`q.txt` 和按图号排列的六张原始 PNG。可按顺序逐图提供，记录实际顺序和上传方式。不要提前告知错误方向，不给逐题反馈。通用说明 [reader.txt](reader.txt) 替换了旧环境的工具名称，保留了原题、判色和输出规则。
3. 把原始输出放在 `build/six-answers/`，每个会话一份，如 `x01.txt`。每份六行，每行先写图号，再写 21 个九位答案。每项的第一位是大写 A 至 D 的样式码，后八位是区分大小写的英数串。格式有误时保留原答，另存整理版并记录改动，不改认读结果。

## 计分

```sh
python3 studies/six-only/study.py score --answers build/six-answers --out build/six-scores
```

如果只做第一批，在 `prepare` 和 `score` 两条命令中都加 `--batch 1`。两个输出目录都需要是新路径，避免覆盖原始答卷或其他轮次。

- `summary.csv` 的 `new,cols456` 行给出右三列疑似左错次数 `left` 和题数 `n`。单批分母 162，两批分母 324。另报逐列、全体和各会话结果。
- `details.csv` 保留每项原位得分、最佳窗口得分和偏移。`shift=-8` 表示疑似读到左邻。`area=reserve` 是配平题，只保留明细。
- 对照 [已存结果](summary.csv) 时，同一批次按相同位置比较。记录可见模型名、日期、客户端、图片传输与查看方式、是否允许复看。仅运行纯六列不能判断混读是否造成偏移。

需要提交复测记录时，可沿用 [runs 模板](../../runs/TEMPLATE.md)，将新答卷和统计放入独立的运行目录，不覆盖本研究的冻结文件。

# 历史字模

compact、rows 与 angles 共用历史实验里用于重绘的 ASCII 字形。文件名中的数字为字符格宽度，单位为像素。每个 JSON 文件只包含单个可打印字符和对应的笔画像素，每个像素依次记录 x、y 与 1 至 3 级覆盖度，留白省略。重绘时仅按需合并这些文件。

Cascadia Mono 用作正文。部分对照从 Inconsolata、Plex、JetBrains 各取易混字符 0、1、l。另有一组 11 px 的 JetBrains 字模用于独立的 ID 表。见各字体随附的许可，许可只涵盖相关字体材料。

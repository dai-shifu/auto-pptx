## Why

生成完成后，用户需要根据提示中的路径去查找 PPT。预览较大的工作表时，用户也需要逐行找到目标项目再勾选。

## What Changes

- 在生成完成窗口保留页数、保存路径和警告，并提供「打开 PPT」和「打开所在文件夹」。
- 在数据预览中添加行搜索。搜索时可批量勾选匹配的行，状态区显示可见行数、总行数和被筛选隐藏的勾选数。
- 同一份数据的搜索变化保留勾选。生成使用全部已勾选的 Excel 行，包括暂时隐藏的行。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `generation-validation`：完成窗口支持打开实际保存的文件及其目录。
- `visual-row-selection`：在现有预览中按文字搜索和勾选筛选结果。

## Impact

涉及桌面界面、使用指南及 GUI 测试。搜索使用已载入的工作表数据，生成入口继续传递实际 Excel 行号。

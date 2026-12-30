# auto-pptx

简体中文 | [English](README.en.md)

将选定的 Excel 数据按 PowerPoint 模板批量生成到一份演示文稿中的桌面工具。

- 支持文本框、表格中的占位符替换。
- 支持每行数据使用多个模板页。
- 可搜索并勾选需要生成的数据行，保存列映射配置。

![生成示意：Excel 数据 + PPT 模板 → 一份生成后的 PPT；日报示例用 5 行数据和 3 页模板生成 5 页报告](docs/images/generation-overview.svg)

![蛋白表达与纯化日报：DEMO-001 项目进展实际成品](examples/bio-daily/previews/slide-02.png)

## 快速开始

第一次使用？跟着[入门指南](docs/getting-started.md)打开公开日报样例，只勾选 **Excel 第 2 行**，生成一页「日报总览」。使用 Windows 发布版无需源码或 Python。

使用自己的配套 `.pptx` 模板和 `.xlsx` 文件时：

1. 启动软件，分别点击“浏览”选择模板和 Excel 文件。
2. 确认工作表、标题行、模板列，以及 **Excel 列 → PPT 占位符**映射。
3. 点击“全选”或逐行勾选需要生成的数据行。输入搜索词后，可点击“勾选筛选结果”。完成勾选后点击“生成 PPT”。

![软件实际界面：已加载日报示例，数据行尚未勾选](docs/images/app-interface.png)

各区域说明见[使用指南](docs/使用培训.md#界面说明)。

生成文件保存在 **Excel 所在目录**，名称为 `output_YYYYMMDD_HHMMSS.pptx`。在生成完成窗口可直接点击“打开 PPT”或“打开所在文件夹”。

## 文档与贡献

- [软件使用者](docs/使用培训.md#软件使用者)：填写数据、操作界面、生成与排错。
- [维护人员](docs/使用培训.md#维护人员)：模板、Excel 格式和 `config.toml`。
- [贡献指南](CONTRIBUTING.md)：从源码运行、测试与提交 PR。
- [开发与构建](docs/开发.md)：模块、示例维护与打包。

欢迎通过 GitHub Issue 反馈问题或提交 PR。反馈时请提供版本、复现步骤和脱敏后的示例。

## 许可证

[MITNC-1.0 (MIT + NO CLAUDE)](LICENSE)。

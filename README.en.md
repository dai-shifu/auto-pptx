# auto-pptx

[简体中文](README.md) | English

A desktop tool that generates a single PowerPoint presentation from selected Excel rows using slide templates.

- Replace placeholders in text boxes and tables.
- Use multiple slide templates for each data row.
- Search and select the rows to include, and save column mappings.

![Excel data + PPT templates → one generated presentation; the daily report example uses 5 data rows and 3 template slides to produce 5 slides](docs/images/generation-overview.en.svg)

![Actual output: DEMO-001 project progress from the protein expression and purification daily report](examples/bio-daily/previews/slide-02.png)

## Quick start

New to auto-pptx? Follow the [onboarding guide](docs/getting-started.md#english) to open the public daily report sample, select only **Excel row 2**, and generate one Daily Overview slide. The Windows release doesn't require source code or Python.

When using your own `.pptx` template and matching `.xlsx` file:

1. Start the application and click “浏览” (Browse) next to each file field to select the template and workbook.
2. Confirm the worksheet, header row, template column, and **Excel column → PowerPoint placeholder** mappings.
3. Select all rows, select individual rows, or enter a search and click “勾选筛选结果” (Select matching rows). Then click “生成 PPT” (Generate PowerPoint).

![Application with the daily report example loaded and no data rows selected](docs/images/app-interface.png)

See the [Chinese interface guide](docs/使用培训.md#界面说明) for details.

The output is saved **in the same folder as the Excel file**, named `output_YYYYMMDD_HHMMSS.pptx`. In the result dialog, click “打开 PPT” (Open PPT) or “打开所在文件夹” (Open containing folder).

## Documentation and contributing

- [Application users (Chinese)](docs/使用培训.md#软件使用者): fill in data, use the interface, generate reports, and troubleshoot.
- [Maintainers (Chinese)](docs/使用培训.md#维护人员): templates, Excel formats, and `config.toml`.
- [Contributing (Chinese)](CONTRIBUTING.md): run from source, test, and submit pull requests.
- [Development and build guide (Chinese)](docs/开发.md): modules, example maintenance, and packaging.

Issues and pull requests are welcome on GitHub. When reporting an issue, include the application version, reproduction steps, and a sanitized example.

## License

[MITNC-1.0 (MIT + NO CLAUDE)](LICENSE).

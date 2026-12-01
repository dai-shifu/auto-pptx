# single-excel-pipeline Specification

## Purpose
Define the primary single-Excel workflow from sheet and row selection through slide generation.
## Requirements
### Requirement: 单 Excel 加载

系统 SHALL 加载用户指定的 Excel 文件及其选定 Sheet，按自动检测或用户选择的标题行读取列名和后续数据行。

#### Scenario: 正常加载

- **WHEN** Excel 文件存在且包含多个 Sheet，用户选择 "Sheet1"
- **THEN** 系统从选定标题行读取列名，并从下一行起读取数据

#### Scenario: 单 Sheet 自动选择

- **WHEN** Excel 文件仅包含一个 Sheet
- **THEN** 系统自动使用该 Sheet，无需用户选择

#### Scenario: Sheet 不存在

- **WHEN** 用户指定的 Sheet 名在当前 Excel 中不存在
- **THEN** 系统输出错误信息并终止生成

### Requirement: 可视化行选择

系统 SHALL 在 Treeview 中展示勾选列、前五个数据列，以及必要时追加的模板列，遵循 `data-preview-columns` 的列选择规则。用户通过复选框勾选要生成的行，勾选状态按 Excel 实际行号记录。

#### Scenario: 默认全不选

- **WHEN** 用户加载 Excel 后首次展示数据
- **THEN** 所有数据行默认不勾选，用户必须勾选数据行或点击“全选”后才能生成

#### Scenario: 勾选行

- **WHEN** 用户勾选第 2 和第 5 行，取消勾选其他行
- **THEN** 生成时仅使用第 2 和第 5 行的数据

#### Scenario: 批量勾选与取消全选

- **WHEN** 用户批量勾选、搜索或取消全选
- **THEN** 系统遵循 `visual-row-selection` 的搜索、批量选择与隐藏行保留规则

#### Scenario: 空数据

- **WHEN** Excel 的指定 Sheet 没有数据行（仅标题行）
- **THEN** Treeview 为空，状态栏提示无数据

### Requirement: 逐行生成 PPT

系统 SHALL 遍历用户勾选的行，对每行读取模板列值（支持 "/" 分割）、直接匹配 `{{tpl::name}}` 标识的 Slide、将同行数据按 mapping 转换后替换占位符。

#### Scenario: 单模板生成

- **WHEN** 用户勾选第 2 行，模板列值为 "Ni-NTA"，PPT 有 `{{tpl::Ni-NTA}}` 标识的 Slide
- **THEN** 系统克隆该 Slide 并替换占位符，生成 1 页

#### Scenario: "/" 分割生成多页

- **WHEN** 用户勾选第 2 行，模板列值为 "Ni-NTA/GST"，PPT 有对应标识的两个 Slide
- **THEN** 系统生成 2 页，分别基于两个模板 Slide，使用相同的行数据替换

#### Scenario: 输出顺序遵循所选 Excel 行和模板列

- **WHEN** 用户勾选多个 Excel 行，且某行模板列以 "/" 指定多个模板
- **THEN** 输出页按所选 Excel 实际行号升序排列，同一行按模板列从左到右的名称顺序生成
- **AND** 输出顺序不依赖模板页在输入 PPT 中的原始排列

#### Scenario: 模板列值无匹配

- **WHEN** 模板列值为 "ABC"，PPT 中没有 `{{tpl::ABC}}` 标识的 Slide
- **THEN** 系统输出警告并跳过该模板

#### Scenario: 空模板列

- **WHEN** 某行模板列值为空
- **THEN** 系统输出警告并跳过该行

#### Scenario: 未勾选任何行

- **WHEN** 用户点击生成但未勾选任何数据行
- **THEN** 系统报错提示至少勾选一行

### Requirement: 删除原始模板页

系统 SHALL 在生成完成后删除所有原始模板 Slide，仅保留通过 clone_slide 生成的新 Slide。

#### Scenario: 模板页删除

- **WHEN** 模板 PPT 有 5 个 Slide，生成了 3 个新 Slide
- **THEN** 最终输出包含 3 个 Slide，原始 5 个模板页全部删除

### Requirement: 生成不依赖项目编号联查

系统 SHALL 仅从选定 Excel 文件及工作表的勾选行取值。系统 SHALL NOT 要求项目编号列、按项目编号查找其他行或文件，或按项目编号去重。存在项目编号列时，系统 SHALL 将其视为普通 Excel 列，可用于占位符映射。

#### Scenario: 工作表没有项目编号列

- **WHEN** 用户勾选的工作表没有项目编号列，但模板列和所需映射有效
- **THEN** 系统按所选行生成，无需提供其他工作簿或项目编号

#### Scenario: 勾选行使用相同项目编号

- **WHEN** 两个勾选行使用相同的项目编号，都匹配到模板，且项目编号列已映射到占位符
- **THEN** 系统使用各行自己的数据生成，不合并或跳过任何一行，且两行的项目编号均可填入各自的输出页

### Requirement: 通过浏览选择输入文件

GUI SHALL 通过「浏览」选择模板 PPT 和 Excel 文件。路径框 SHALL 只读，不接受直接输入或粘贴来换文件。取消选择 SHALL 保持当前状态。

#### Scenario: 切换或取消选择文件

- **WHEN** 用户通过「浏览」选中文件
- **THEN** GUI 显示所选路径并刷新对应输入
- **AND** 再次打开浏览对话框但取消时，路径、预览与勾选保持不变

### Requirement: GUI 生成前要求有效模板列

GUI SHALL 按当前工作表有效的模板列生成，SHALL NOT 在模板列未选中或不属于当前工作表标题时调用生成入口重新识别。此要求不改变直接调用生成模块时的行为。

#### Scenario: 未选模板列但其他设置有效

- **WHEN** 文件、工作表和勾选行都有效，但「模板列」未选中，用户点击「生成 PPT」
- **THEN** GUI 提示用户在「模板列」下拉框中选择用于匹配 PPT 模板的 Excel 列
- **AND** 不调用生成入口，不输出文件，不保存配置

#### Scenario: 自动识别已选中有效模板列

- **WHEN** GUI 已自动选中当前标题中的有效模板列，且生成所需的其他设置有效
- **THEN** 用户可以直接生成，不需要再次选择同一列

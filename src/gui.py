"""tkinter GUI：单 Excel + 可视化行选择工作流。"""
import sys
import tkinter as tk
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .auto_detect import (
    TemplateMetadata,
    analyze_template,
    detect_from_metadata,
    detect_header_row,
)
from .config import Config, load_config, save_config
from .excel_reader import read_sheet_rows
from .gui_layout import (
    MappingPane,
    Workspace,
    configure_preview_row_height,
    preferred_preview_widths,
    preview_column_widths,
)
from .gui_output import show_generation_result
from .gui_tooltip import TreeviewTooltip
from .gui_window import size_main_window
from .generator import generate
from .pptx_engine import load_template


@dataclass(frozen=True)
class _GenerationSettings:
    sheet_name: str
    header_row: int
    template_column: str | None
    mapping: dict[str, str]
    selected_rows: tuple[int, ...]


def _get_config_path() -> Path:
    """返回 config.toml 路径。exe 同目录（打包）或项目根目录（开发），均由 sys.argv[0] 自动定位。"""
    return Path(sys.argv[0]).resolve().parent / "config.toml"


CONFIG_PATH = _get_config_path()


def _preview_columns(
    headers: list[str], template_column: str = "",
) -> list[tuple[int, str]]:
    """返回前五列，并在必要时追加当前模板列。"""
    columns = list(enumerate(headers[:5]))
    visible_headers = {header for _, header in columns}
    if template_column and template_column not in visible_headers:
        try:
            template_index = headers.index(template_column)
        except ValueError:
            pass
        else:
            columns.append((template_index, template_column))
    return columns


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Auto PPTX Generator")
        root.resizable(True, True)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(2, weight=1)

        # ── 模板 PPT ──
        frm = ttk.Frame(root, padding=10)
        frm.grid(row=0, column=0, sticky="ew")
        frm.columnconfigure(1, weight=1)

        ttk.Label(frm, text="模板 PPT:").grid(row=0, column=0, sticky="w")
        self.tpl_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.tpl_var, width=50, state="readonly").grid(
            row=0, column=1, padx=5, sticky="ew",
        )
        ttk.Button(frm, text="浏览", command=self._browse_tpl).grid(row=0, column=2)

        # ── Excel 文件 ──
        ttk.Label(frm, text="Excel 文件:").grid(row=1, column=0, sticky="w", pady=(5, 0))
        self.excel_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.excel_var, width=50, state="readonly").grid(
            row=1, column=1, padx=5, pady=(5, 0), sticky="ew",
        )
        ttk.Button(frm, text="浏览", command=self._browse_excel).grid(row=1, column=2, pady=(5, 0))

        # ── Sheet 选择 + 标题行 + 模板列 ──
        sheet_frm = ttk.Frame(root, padding=10)
        sheet_frm.grid(row=1, column=0, sticky="ew")
        sheet_frm.columnconfigure(1, weight=1)
        sheet_frm.columnconfigure(5, weight=1)
        ttk.Label(sheet_frm, text="Sheet:").grid(row=0, column=0)
        self.sheet_var = tk.StringVar()
        self.sheet_combo = ttk.Combobox(sheet_frm, textvariable=self.sheet_var, width=25, state="readonly")
        self.sheet_combo.grid(row=0, column=1, sticky="ew", padx=5)
        self.sheet_combo.bind("<<ComboboxSelected>>", self._on_sheet_change)

        ttk.Label(sheet_frm, text="标题行:").grid(row=0, column=2, padx=(20, 0))
        self.hrow_var = tk.IntVar(value=1)
        self.hrow_spin = ttk.Spinbox(sheet_frm, textvariable=self.hrow_var, from_=1, to=15, width=4,
                                     command=self._on_header_row_change)
        self.hrow_spin.grid(row=0, column=3, padx=5)

        ttk.Label(sheet_frm, text="模板列:").grid(row=0, column=4, padx=(20, 0))
        self.tcol_var = tk.StringVar()
        self.tcol_combo = ttk.Combobox(sheet_frm, textvariable=self.tcol_var, width=15, state="readonly")
        self.tcol_combo.grid(row=0, column=5, sticky="ew", padx=5)
        self.tcol_combo.bind("<<ComboboxSelected>>", self._on_tcol_change)

        # ── Treeview 数据预览 ──
        self.workspace = Workspace(root, on_adjust=self._hide_tooltip)
        self.workspace.grid(row=2, column=0, sticky="nsew")
        tree_frm = self.preview_frame = ttk.Frame(self.workspace, padding=10)
        tree_frm.columnconfigure(0, weight=1)
        tree_frm.rowconfigure(2, weight=1)
        self.workspace.add(tree_frm, weight=7)

        ttk.Label(
            tree_frm, text="数据预览 (☑ = 生成)", font=("", 9, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))

        btn_row = ttk.Frame(tree_frm)
        btn_row.grid(row=1, column=0, sticky="ew", pady=(0, 5))
        btn_row.columnconfigure(1, weight=1)
        ttk.Label(btn_row, text="搜索行").grid(row=0, column=0, sticky="w")
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(btn_row, textvariable=self.search_var, width=18)
        self.search_entry.grid(row=0, column=1, sticky="ew", padx=5)
        self.clear_search_btn = ttk.Button(
            btn_row, text="清除搜索", command=lambda: self.search_var.set(""), state="disabled",
        )
        self.clear_search_btn.grid(row=0, column=2, padx=(0, 10))
        self.select_rows_btn = ttk.Button(
            btn_row, text="全选", command=self._select_all, width=14, state="disabled",
        )
        self.select_rows_btn.grid(row=0, column=3, padx=(0, 5))
        ttk.Button(btn_row, text="取消全选", command=self._deselect_all).grid(row=0, column=4)
        self.selection_var = tk.StringVar(value="显示 0/0 行 · 已勾选 0 行")
        ttk.Label(btn_row, textvariable=self.selection_var).grid(row=0, column=5, padx=(10, 0))

        columns = ("#",)
        table = ttk.Frame(tree_frm)
        table.grid(row=2, column=0, sticky="nsew")
        table.columnconfigure(0, weight=1)
        table.rowconfigure(0, weight=1)
        self.tree = ttk.Treeview(table, columns=columns, show="headings", height=12)
        if root.tk.call("tk", "windowingsystem") == "win32":
            configure_preview_row_height(self.tree)
        self.tree.heading("#", text="☑")
        self.tree.column("#", width=40, minwidth=40, anchor="center", stretch=False)
        self.tree.grid(row=0, column=0, sticky="nsew")

        self.tree_scroll = ttk.Scrollbar(
            table, orient="vertical", command=self.tree.yview,
        )
        self.tree_scroll.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=self._on_tree_scroll)

        self.tree.bind("<Button-1>", self._on_tree_click)
        # Explicit Linux wheel bindings also work on Tk 9, which omits these.
        self.tree.bind("<Button-4>", lambda _event: self._scroll_tree(-1))
        self.tree.bind("<Button-5>", lambda _event: self._scroll_tree(1))
        self.tree.bind("<Configure>", self._resize_tree_columns)
        self.tooltip = TreeviewTooltip(self.tree)

        # ── 映射区 ──
        self.mapping_pane = MappingPane(self.workspace)
        self.workspace.add(self.mapping_pane, weight=3)
        self.mapping_frame = self.mapping_pane.content
        self.mapping_widgets: list[tuple[str, tk.StringVar]] = []

        # ── 生成按钮 + 状态 ──
        btn_frm = ttk.Frame(root, padding=10)
        btn_frm.grid(row=3, column=0, sticky="ew")
        btn_frm.columnconfigure(1, weight=1)
        self.generate_btn = ttk.Button(btn_frm, text="生成 PPT", command=self._generate)
        self.generate_btn.grid(row=0, column=0, sticky="w")
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(btn_frm, textvariable=self.status_var, width=1).grid(
            row=0, column=1, sticky="ew", padx=10,
        )

        # 内部状态
        self._loaded_sheet: tuple[str, str, int] | None = None
        self._headers: list[str] = []
        self._rows: list[list[str]] = []
        self._checked: set[int] = set()
        self._preview_items: list[str] = []
        self._preview_width_preferences: list[int] = []
        self._placeholders: list[str] = []
        self._auto_mapping: dict[str, str] = {}  # excel_col → placeholder
        self._explicit_mapping: dict[str, str | None] = {}
        self._template_cache_key: tuple[str, int, int] | None = None
        self._template_metadata: TemplateMetadata | None = None

        self._preferred_template_column: str | None = None

        # 标题行：可通过 Spinbox 或 auto-detect 设置
        self._header_row: int = 1
        self._hrow_from_config: bool = False
        self.search_var.trace_add("write", self._apply_row_filter)

        # 启动时加载 config.toml
        self._auto_load_config()

    # ── 文件浏览 ──

    def _browse_tpl(self):
        path = filedialog.askopenfilename(filetypes=[("PPT 文件", "*.pptx")])
        if path:
            self.tpl_var.set(path)
            self._refresh_all()

    def _browse_excel(self):
        path = filedialog.askopenfilename(filetypes=[("Excel 文件", "*.xlsx")])
        if path:
            self.excel_var.set(path)
            self._update_sheets(path)

    def _update_sheets(self, excel_path: str):
        try:
            from openpyxl import load_workbook
            wb = load_workbook(excel_path, read_only=True)
            sheets = wb.sheetnames
            wb.close()
            if not sheets:
                raise ValueError("Excel 中没有可读取的工作表")
        except Exception as e:
            self.sheet_combo["values"] = ()
            self.sheet_var.set("")
            self._clear_sheet_preview()
            self.status_var.set(f"读取 Sheet 失败: {e}")
            return

        self.sheet_combo["values"] = sheets
        self.sheet_var.set(sheets[0])
        self._refresh_all()

    def _on_sheet_change(self, _event=None):
        self._refresh_all()

    def _on_tcol_change(self, _event=None):
        column = self.tcol_var.get()
        self._preferred_template_column = column or None
        visible_columns = ("#", *(name for _, name in _preview_columns(self._headers, column)))
        if self.tree["columns"] != visible_columns:
            self._rebuild_treeview()

    def _on_header_row_change(self):
        self._header_row = self.hrow_var.get()
        self._hrow_from_config = True  # 用户手动选择，阻止 auto-detect 覆盖
        self._refresh_all()

    # ── 刷新逻辑 ──

    def _set_template_columns(self, headers: list[str]) -> None:
        columns = [header for header in headers if header]
        self.tcol_combo["values"] = columns
        preferred = self._preferred_template_column
        self.tcol_var.set(preferred if preferred in columns else "")

    def _clear_sheet_preview(self) -> None:
        self._loaded_sheet = None
        self._headers.clear()
        self._rows.clear()
        self._checked.clear()
        self._set_template_columns([])
        self._auto_mapping = {}
        self._placeholders = []
        self._rebuild_treeview(reset_search=True)
        self._rebuild_mapping()

    def _refresh_all(self):
        """Sheet 切换或 PPT/Excel 变化时刷新 Treeview 和映射。"""
        excel_path = self.excel_var.get()
        sheet_name = self.sheet_var.get()
        if not excel_path or not sheet_name:
            self._clear_sheet_preview()
            return

        try:
            header = self._header_row
            if not self._hrow_from_config and self.tpl_var.get():
                header = self._detect_header_row
            headers, rows = read_sheet_rows(excel_path, sheet_name, header_row=header)
            loaded_sheet = (excel_path, sheet_name, self._header_row)
            data_changed = (
                loaded_sheet != self._loaded_sheet
                or headers != self._headers
                or rows != self._rows
            )
            if data_changed:
                self._checked.clear()
            self._loaded_sheet = loaded_sheet
            self._headers, self._rows = headers, rows
            self._set_template_columns(self._headers)
            self.status_var.set("就绪" if rows else "当前工作表无数据")
            self._auto_detect()
            self._rebuild_treeview(reset_search=data_changed)
            self._rebuild_mapping()
        except Exception as e:
            self._clear_sheet_preview()
            self.status_var.set(f"加载数据失败: {e}")

    def _detect_header_row(self, candidates: list[list[str]]) -> int:
        """根据前几行和模板标识选择标题行；不能检测时保留当前值。"""
        if len(candidates) > 1:
            try:
                metadata = self._template_metadata_for(self.tpl_var.get())
                if metadata.template_names:
                    self._header_row = detect_header_row(set(metadata.template_names), candidates)
                    self.hrow_var.set(self._header_row)
            except Exception:
                pass
        return self._header_row

    def _auto_detect(self):
        """自动检测模板列和映射。"""
        self._auto_mapping = {}
        self._placeholders = []
        tpl_path = self.tpl_var.get()
        if not tpl_path or not self._headers:
            return

        try:
            metadata = self._template_metadata_for(tpl_path)
            detection = detect_from_metadata(metadata, self._headers, self._rows)
            # 映射建议依赖当前 Excel/Sheet/标题行，每次数据刷新都重新计算。
            # config 和用户手动选择保存在 _explicit_mapping 中并在 UI 层覆盖建议。
            self._auto_mapping = detection.mapping  # {excel_col: placeholder}
            self._placeholders = list(metadata.placeholders)

            if self._preferred_template_column not in self._headers:
                self.tcol_var.set(detection.template_column or "")

            if detection.conflicts:
                names = ", ".join(conflict.placeholder for conflict in detection.conflicts)
                self.status_var.set(f"自动映射存在冲突，请手动确认: {names}")

        except Exception as e:
            self.status_var.set(f"自动检测失败: {e}")

    def _template_metadata_for(self, template_path: str) -> TemplateMetadata:
        """仅缓存由 PPT 决定的元数据；Excel 相关检测始终重新执行。"""
        path = Path(template_path).resolve()
        stat = path.stat()
        cache_key = (str(path), stat.st_mtime_ns, stat.st_size)
        if cache_key != self._template_cache_key or self._template_metadata is None:
            self._template_metadata = analyze_template(load_template(path))
            self._template_cache_key = cache_key
        return self._template_metadata

    # ── Treeview ──

    def _hide_tooltip(self) -> None:
        tooltip = getattr(self, "tooltip", None)
        if tooltip is not None:
            tooltip.hide()

    def _on_tree_scroll(self, first: str, last: str) -> None:
        self._hide_tooltip()
        self.tree_scroll.set(first, last)

    def _scroll_tree(self, units: int) -> str:
        self._hide_tooltip()
        self.tree.yview_scroll(units, "units")
        return "break"

    def _resize_tree_columns(self, _event=None) -> None:
        """Resize columns only; keep row items, selection and full values intact."""
        width = self.tree.winfo_width()
        if width <= 42:
            return
        columns = self.tree["columns"][1:]
        width_key = (width, columns)
        if getattr(self, "_tree_width_key", None) == width_key:
            return
        self._tree_width_key = width_key
        self._hide_tooltip()
        # bbox exposes the theme's real left inset (border width varies by theme).
        visible_row = self.tree.identify_row(self.tree.winfo_height() // 2)
        bounds = self.tree.bbox(visible_row, "#1") if visible_row else ()
        inset = bounds[0] if bounds else 2
        widths = preview_column_widths(width - 2 * inset, self._preview_width_preferences)
        for column, column_width in zip(columns, widths):
            self.tree.column(column, width=column_width, minwidth=0, stretch=False)
        self.tree.xview_moveto(0)

    def _rebuild_treeview(self, *, reset_search: bool = False):
        """按当前数据、预览列和勾选重建 Treeview。"""
        self._hide_tooltip()
        self.tree.delete(*self._preview_items)
        self._preview_items.clear()
        display_cols = _preview_columns(self._headers, self.tcol_var.get())

        tree_cols = ["#"] + [h for _, h in display_cols]
        self.tree["columns"] = tree_cols
        self.tree.heading("#", text="☑")
        self.tree.column("#", width=40, minwidth=40, anchor="center", stretch=False)
        for _, h in display_cols:
            self.tree.heading(h, text=h)
            self.tree.column(h, width=120, minwidth=0, stretch=False)
        self._preview_width_preferences = preferred_preview_widths(self.tree, display_cols, self._rows)
        self._tree_width_key = None

        for excel_row, row in enumerate(self._rows, start=self._header_row + 1):
            values = [self._checkbox_text(excel_row)] + [row[idx] for idx, _ in display_cols]
            item = self.tree.insert("", "end", iid=str(excel_row), values=values)
            self._preview_items.append(item)
        self.tree.yview_moveto(0)

        if reset_search and self.search_var.get():
            self.search_var.set("")
        else:
            self._apply_row_filter()

    def _apply_row_filter(self, *_args):
        search_text = self.search_var.get()
        query = search_text.strip().casefold()
        if query:
            visible_items = tuple(
                item for item, row in zip(self._preview_items, self._rows)
                if any(query in value.casefold() for value in row)
            )
        else:
            visible_items = tuple(self._preview_items)
        if visible_items != self.tree.get_children():
            self._hide_tooltip()
            self.tree.set_children("", *visible_items)
            focused_item = self.tree.focus()
            if focused_item and focused_item not in visible_items:
                self.tree.focus("")
            self.tree.yview_moveto(0)
        self._resize_tree_columns()
        self.clear_search_btn.configure(state="normal" if search_text else "disabled")
        self.select_rows_btn.configure(
            text="勾选筛选结果" if query else "全选",
            state="normal" if visible_items else "disabled",
        )
        self._update_selection_status()

    def _checkbox_text(self, row_idx: int) -> str:
        return "☑" if row_idx in self._checked else "☐"

    def _on_tree_click(self, event):
        region = self.tree.identify_region(event.x, event.y)
        self._hide_tooltip()
        if region == "separator":
            return "break"
        col = self.tree.identify_column(event.x)
        if region != "cell" or col != "#1":
            return
        item = self.tree.identify_row(event.y)
        if not item:
            return
        try:
            row_idx = int(item)
        except ValueError:
            return
        if row_idx in self._checked:
            self._checked.discard(row_idx)
        else:
            self._checked.add(row_idx)
        self.tree.set(item, "#", self._checkbox_text(row_idx))
        self._update_selection_status()
        return "break"   # 阻止 Treeview 默认选中行为

    def _select_all(self):
        for item in self.tree.get_children():
            row_idx = int(item)
            self._checked.add(row_idx)
            self.tree.set(item, "#", "☑")
        self._update_selection_status()

    def _deselect_all(self):
        for row in self._checked:
            self.tree.set(str(row), "#", "☐")
        self._checked.clear()
        self._update_selection_status()

    def _update_selection_status(self):
        visible_rows = self.tree.get_children()
        selected_count = len(self._checked)
        status = f"显示 {len(visible_rows)}/{len(self._rows)} 行 · 已勾选 {selected_count} 行"
        if selected_count and len(visible_rows) < len(self._rows):
            hidden_count = selected_count - sum(int(row) in self._checked for row in visible_rows)
            if hidden_count:
                status += f"（{hidden_count} 行未显示）"
        self.selection_var.set(status)

    # ── 映射区 ──

    def _rebuild_mapping(self):
        """Rebuild mapping controls while preserving explicit choices."""
        self.mapping_pane.clear()
        self.mapping_widgets.clear()

        if not self._headers:
            return

        ph_choices = ["(不映射)"] + self._placeholders

        headers = [h for h in self._headers if h]  # 跳过空标题
        cells = []
        for header in headers:
            cell = ttk.Frame(self.mapping_frame)
            cell.columnconfigure(0, weight=1)
            cells.append(cell)

            ttk.Label(cell, text=header, width=14, anchor="e").grid(
                row=0, column=0, sticky="ew",
            )
            ttk.Label(cell, text=" → ", foreground="gray").grid(row=0, column=1)

            explicit = self._explicit_mapping.get(header, ...)
            suggested = self._auto_mapping.get(header, "(不映射)") if explicit is ... else explicit
            var = tk.StringVar(value=suggested if suggested else "(不映射)")
            combo = ttk.Combobox(cell, textvariable=var, values=ph_choices, width=14, state="readonly")
            combo.grid(row=0, column=2)
            combo.bind(
                "<<ComboboxSelected>>",
                lambda _event, col=header, value=var: self._remember_mapping(col, value.get()),
            )
            self.mapping_widgets.append((header, var))
        self.mapping_pane.set_cells(cells)

    def _remember_mapping(self, excel_col: str, placeholder: str) -> None:
        """记录用户显式选择，使后续数据刷新不会覆盖它。"""
        self._explicit_mapping[excel_col] = None if placeholder == "(不映射)" else placeholder

    # ── 生成 ──

    def _current_settings(self) -> _GenerationSettings:
        mapping: dict[str, str] = {}
        for column, var in self.mapping_widgets:
            value = var.get()
            if value and value != "(不映射)":
                mapping[column] = value
        return _GenerationSettings(
            self.sheet_var.get(),
            self._header_row,
            self.tcol_var.get() or None,
            mapping,
            tuple(sorted(self._checked)),
        )

    def _generate(self):
        tpl_path = self.tpl_var.get()
        excel_path = self.excel_var.get()
        sheet_name = self.sheet_var.get()

        if not tpl_path:
            messagebox.showerror("错误", "请选择模板 PPT")
            return
        if not excel_path:
            messagebox.showerror("错误", "请选择 Excel 文件")
            return
        if not sheet_name:
            messagebox.showerror("错误", "请选择 Sheet")
            return
        if not self._checked:
            messagebox.showerror("错误", "请至少勾选一行数据")
            return

        try:
            settings = self._current_settings()
            template_column = settings.template_column
            if not template_column or template_column not in self._headers:
                messagebox.showerror(
                    "错误", "未确定模板列。请在「模板列」下拉框中选择用于匹配 PPT 模板的 Excel 列。",
                )
                return
            prs = load_template(tpl_path)
            output = Path(excel_path).parent / f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"
            result = generate(
                prs,
                excel_path,
                settings.sheet_name,
                list(settings.selected_rows),
                output,
                template_column=template_column,
                mapping=settings.mapping,
                header_row=settings.header_row,
            )

        except Exception as e:
            self.status_var.set(f"错误: {e}")
            messagebox.showerror("错误", str(e))
            return

        config = Config(
            template_column=template_column,
            header_row=settings.header_row,
            mapping=settings.mapping,
        )
        try:
            CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
            save_config(config, CONFIG_PATH)
        except OSError as error:
            result.warnings.append(f"无法保存列映射配置：{error}")

        self.status_var.set(f"生成完成: {result.generated_pages} 页 → {result.output_path}")
        show_generation_result(self.root, result)

    def _auto_load_config(self):
        """启动时加载 config.toml，文件不存在则创建空配置。"""
        try:
            config = load_config(CONFIG_PATH)
            # 首次启动时自动写入 config.toml 到磁盘
            if not CONFIG_PATH.exists():
                save_config(config, CONFIG_PATH)
            self._preferred_template_column = config.template_column or None
            self._explicit_mapping = dict(config.mapping)
            if config.header_row:
                self._header_row = config.header_row
                self.hrow_var.set(config.header_row)
                self._hrow_from_config = True
            self.status_var.set("已从 config.toml 加载配置")
        except Exception as e:
            self.status_var.set(f"配置加载失败: {e}")


def main() -> None:
    if sys.platform == "win32":
        from ctypes import windll

        # Set system DPI awareness in the GUI process before Tk creates a window.
        windll.user32.SetProcessDPIAware()
    root = tk.Tk()
    root.withdraw()
    App(root)
    size_main_window(root)
    root.deiconify()
    root.mainloop()


if __name__ == "__main__":
    main()

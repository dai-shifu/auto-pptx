"""Display generation results and open them with the desktop's default applications."""

import os
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from .generator import GenerationResult
from .gui_window import center_dialog


def _launch_path(path: Path) -> subprocess.Popen[bytes] | None:
    if sys.platform == "win32":
        os.startfile(str(path))
        return None

    opener = "open" if sys.platform == "darwin" else "xdg-open"
    return subprocess.Popen(
        [opener, str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )


def show_generation_result(parent: tk.Tk, result: GenerationResult) -> None:
    """Keep the saved path and any generation warnings visible alongside the actions."""
    output = result.output_path.absolute()
    dialog = tk.Toplevel(parent)
    dialog.withdraw()
    dialog.title("生成完成")
    dialog.transient(parent)
    dialog.columnconfigure(0, weight=1)
    dialog.rowconfigure(0, weight=1)
    dialog.bind("<Escape>", lambda _event: dialog.destroy())

    content = ttk.Frame(dialog, padding=16)
    content.grid(sticky="nsew")
    content.columnconfigure(0, weight=1)
    ttk.Label(content, text=f"已生成 {result.generated_pages} 页").grid(
        row=0, column=0, sticky="w"
    )
    ttk.Label(content, text="保存路径").grid(row=1, column=0, pady=(12, 4), sticky="w")
    output_path = ttk.Entry(content, width=60)
    output_path.insert(0, str(output))
    output_path.state(["readonly"])
    output_path.grid(row=2, column=0, sticky="ew")

    if result.warnings:
        ttk.Label(content, text="生成警告").grid(row=3, column=0, pady=(12, 4), sticky="w")
        warning_area = ttk.Frame(content)
        warning_area.grid(row=4, column=0, sticky="nsew")
        warning_area.columnconfigure(0, weight=1)
        warning_area.rowconfigure(0, weight=1)
        content.rowconfigure(4, weight=1)
        warnings = tk.Text(
            warning_area, width=1, height=min(8, len(result.warnings) * 2),
            wrap="word", font="TkDefaultFont",
        )
        scrollbar = ttk.Scrollbar(warning_area, orient="vertical", command=warnings.yview)
        warnings.configure(yscrollcommand=scrollbar.set)
        warnings.insert("1.0", "\n".join(f"• {warning}" for warning in result.warnings))
        warnings.configure(state="disabled")
        warnings.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    def open_path(path: Path, *, folder: bool) -> None:
        error_title = "无法打开所在文件夹" if folder else "无法打开 PPT"

        def report_error(detail: str) -> None:
            messagebox.showwarning(error_title, f"{detail}\n\n{path}", parent=dialog)

        try:
            exists = path.is_dir() if folder else path.is_file()
            if not exists:
                raise FileNotFoundError("找不到目标文件夹。" if folder else "找不到生成的 PPT 文件。")
            process = _launch_path(path)
        except OSError as error:
            report_error(str(error))
            return

        if process is None:
            return

        def check_launcher() -> None:
            return_code = process.poll()
            if not dialog.winfo_exists():
                return
            if return_code is None:
                parent.after(200, check_launcher)
            elif return_code:
                report_error("系统无法打开此路径，请检查默认应用或系统文件管理器。")

        parent.after(200, check_launcher)

    buttons = ttk.Frame(content)
    buttons.grid(row=5, column=0, pady=(16, 0), sticky="e")
    ttk.Button(
        buttons, text="打开 PPT", command=lambda: open_path(output, folder=False)
    ).grid(row=0, column=0, padx=(0, 8))
    ttk.Button(
        buttons, text="打开所在文件夹", command=lambda: open_path(output.parent, folder=True)
    ).grid(row=0, column=1, padx=(0, 8))
    close_button = ttk.Button(buttons, text="关闭", command=dialog.destroy)
    close_button.grid(row=0, column=2)

    def take_focus(event: tk.Event) -> None:
        if event.widget is dialog:
            dialog.grab_set()
            close_button.focus_set()

    dialog.bind("<Map>", take_focus)
    center_dialog(dialog, parent)
    dialog.deiconify()

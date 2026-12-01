"""Tests for the generated-file actions and their failure handling."""

import subprocess
import tkinter as tk
from tkinter import ttk
from unittest.mock import Mock, call

import pytest

from src import gui_output, gui_window
from src.generator import GenerationResult


@pytest.fixture
def root(request):
    try:
        window = tk.Tk()
    except tk.TclError as error:
        if request.config.getoption("--require-gui"):
            pytest.fail(f"Required Tk display unavailable: {error}")
        pytest.skip(f"Tk display unavailable: {error}")
    try:
        window.update()
        yield window
    finally:
        window.destroy()


def _descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from _descendants(child)


def _show_result(root, output_path):
    result = GenerationResult(output_path, 3, warnings=["未找到模板：detail"])
    gui_output.show_generation_result(root, result)
    root.update()
    dialog = next(widget for widget in root.winfo_children() if isinstance(widget, tk.Toplevel))
    buttons = {
        widget.cget("text"): widget for widget in _descendants(dialog)
        if isinstance(widget, ttk.Button)
    }
    return dialog, buttons


@pytest.mark.parametrize("warnings", [[], ["未找到模板：detail"]])
def test_dialog_is_centered_before_it_maps(root, tmp_path, monkeypatch, warnings):
    root.geometry("360x240+20+26")
    root.update()
    work_area = gui_window._work_area
    observed = []

    def check_withdrawn(window, anchor):
        assert anchor is root
        assert window.state() == "withdrawn"
        assert not window.winfo_ismapped()
        area = work_area(window, anchor)
        observed.append(area)
        return area

    monkeypatch.setattr(gui_window, "_work_area", check_withdrawn)
    result = GenerationResult(tmp_path / "报告.pptx", 3, warnings=warnings)
    gui_output.show_generation_result(root, result)
    root.update()

    dialog = next(widget for widget in root.winfo_children() if isinstance(widget, tk.Toplevel))
    assert root.grab_current() is dialog
    area, = observed
    assert dialog.geometry() == area.centered_geometry(dialog.winfo_reqwidth(), dialog.winfo_reqheight())


def test_actions_open_the_generated_file_and_its_folder(root, tmp_path, monkeypatch):
    output = tmp_path / "报告 01.pptx"
    output.touch()
    launch = Mock(return_value=None)
    monkeypatch.setattr(gui_output, "_launch_path", launch)

    dialog, buttons = _show_result(root, output)
    contents = list(_descendants(dialog))
    assert any(
        isinstance(widget, ttk.Label) and widget.cget("text") == "已生成 3 页"
        for widget in contents
    )
    path_entry = next(widget for widget in contents if isinstance(widget, ttk.Entry))
    warning_text = next(widget for widget in contents if isinstance(widget, tk.Text))
    assert path_entry.get() == str(output)
    assert warning_text.get("1.0", "end-1c") == "• 未找到模板：detail"
    launch.assert_not_called()
    buttons["打开 PPT"].invoke()
    buttons["打开所在文件夹"].invoke()
    assert launch.call_args_list == [call(output), call(tmp_path)]
    assert dialog.winfo_exists()
    buttons["关闭"].invoke()
    assert not dialog.winfo_exists()


def test_launch_failure_keeps_result_and_folder_action_available(root, tmp_path, monkeypatch):
    output = tmp_path / "已保存.pptx"
    output.touch()
    launch = Mock(side_effect=[OSError("找不到默认应用"), None])
    warning = Mock()
    monkeypatch.setattr(gui_output, "_launch_path", launch)
    monkeypatch.setattr(gui_output.messagebox, "showwarning", warning)

    dialog, buttons = _show_result(root, output)
    buttons["打开 PPT"].invoke()
    warning.assert_called_once_with("无法打开 PPT", f"找不到默认应用\n\n{output}", parent=dialog)
    assert output.exists()
    assert dialog.winfo_exists()

    buttons["打开所在文件夹"].invoke()
    assert launch.call_args_list == [call(output), call(tmp_path)]


def test_unsuccessful_launcher_exit_is_reported_after_the_click(root, tmp_path, monkeypatch):
    output = tmp_path / "报告.pptx"
    output.touch()
    launcher = Mock()
    launcher.poll.return_value = 3
    warning = Mock()
    monkeypatch.setattr(gui_output, "_launch_path", Mock(return_value=launcher))
    monkeypatch.setattr(gui_output.messagebox, "showwarning", warning)

    dialog, buttons = _show_result(root, output)
    timer = Mock()
    monkeypatch.setattr(root, "after", timer)
    buttons["打开 PPT"].invoke()
    warning.assert_not_called()
    _, check_launcher = timer.call_args.args
    check_launcher()
    warning.assert_called_once()
    assert warning.call_args.args[0] == "无法打开 PPT"
    assert warning.call_args.kwargs["parent"] == dialog


def test_closing_result_stops_polling_an_unfinished_launcher(root, tmp_path, monkeypatch):
    output = tmp_path / "报告.pptx"
    output.touch()
    launcher = Mock()
    launcher.poll.return_value = None
    monkeypatch.setattr(gui_output, "_launch_path", Mock(return_value=launcher))

    _, buttons = _show_result(root, output)
    timer = Mock()
    monkeypatch.setattr(root, "after", timer)
    buttons["打开 PPT"].invoke()
    buttons["关闭"].invoke()

    _, check_launcher = timer.call_args.args
    check_launcher()
    timer.assert_called_once()


def test_windows_uses_default_association(tmp_path, monkeypatch):
    path = tmp_path / "报告 01.pptx"
    startfile = Mock()
    monkeypatch.setattr(gui_output.sys, "platform", "win32")
    monkeypatch.setattr(gui_output.os, "startfile", startfile, raising=False)

    assert gui_output._launch_path(path) is None
    startfile.assert_called_once_with(str(path))


@pytest.mark.parametrize(("platform", "opener"), [("darwin", "open"), ("linux", "xdg-open")])
def test_other_platforms_pass_the_path_as_one_argument(tmp_path, monkeypatch, platform, opener):
    path = tmp_path / "报告 01.pptx"
    popen = Mock()
    monkeypatch.setattr(gui_output.sys, "platform", platform)
    monkeypatch.setattr(gui_output.subprocess, "Popen", popen)

    assert gui_output._launch_path(path) is popen.return_value
    popen.assert_called_once_with(
        [opener, str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )

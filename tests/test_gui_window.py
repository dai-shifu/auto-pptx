"""Regression tests for startup geometry in the display's coordinate space."""

from unittest.mock import Mock

import pytest

from src import gui_window


@pytest.mark.parametrize(
    "area, request_size, minimum, geometry",
    [
        # Full-size desktop with a bottom taskbar, including native decorations.
        (gui_window._WorkArea(0, 0, 2560, 1368, 16, 42), (900, 540),
         (1000, 600), "2160x1217+192+54"),
        # Display left of the primary, with a taskbar at the top.
        (gui_window._WorkArea(-1920, 40, 1920, 1040, 16, 40), (900, 540),
         (1000, 600), "1616x917+-1776+81"),
        # Grow beyond the percentage target to fit the requested layout when possible.
        (gui_window._WorkArea(0, 0, 1280, 672, 16, 40), (1120, 800),
         (1000, 600), "1120x632+72+0"),
        # When even the minimum cannot fit, don't place the frame outside the work area.
        (gui_window._WorkArea(48, 0, 800, 560, 16, 40), (900, 540),
         (784, 520), "784x520+48+0"),
    ],
)
def test_main_size_uses_work_area(monkeypatch, area, request_size, minimum, geometry):
    window = Mock()
    window.winfo_reqwidth.return_value, window.winfo_reqheight.return_value = request_size
    work_area = Mock(return_value=area)
    monkeypatch.setattr(gui_window, "_work_area", work_area)

    gui_window.size_main_window(window)

    work_area.assert_called_once_with(window, window)
    window.minsize.assert_called_once_with(*minimum)
    window.geometry.assert_called_once_with(geometry)


def test_screen_fallback_leaves_room_for_desktop_controls(monkeypatch):
    monkeypatch.setattr(gui_window.sys, "platform", "win32")
    monkeypatch.setattr(gui_window, "_windows_work_area", lambda *_args: None)
    window = Mock()
    window.winfo_screenwidth.return_value = 1280
    window.winfo_screenheight.return_value = 720

    assert gui_window._work_area(window, window) == gui_window._WorkArea(32, 48, 1216, 624)

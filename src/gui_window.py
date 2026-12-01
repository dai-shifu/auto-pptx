"""Place Tk windows in the work area of their display."""

import sys
import tkinter as tk
from dataclasses import dataclass


@dataclass(frozen=True)
class _WorkArea:
    left: int
    top: int
    width: int
    height: int
    frame_width: int = 0
    frame_height: int = 0

    def fit(self, width: int, height: int) -> tuple[int, int]:
        return (
            max(1, min(width, self.width - self.frame_width)),
            max(1, min(height, self.height - self.frame_height)),
        )

    def centered_geometry(self, width: int, height: int) -> str:
        width, height = self.fit(width, height)
        x = self.left + (self.width - width - self.frame_width) // 2
        y = self.top + (self.height - height - self.frame_height) // 2
        # In Tk, a leading '-' means distance from the far edge; '+-N' is
        # an absolute negative offset, needed for screens left/above (0, 0).
        return f"{width}x{height}+{x}+{y}"


def _windows_work_area(window: tk.Tk | tk.Toplevel, anchor: tk.Tk) -> _WorkArea | None:
    from ctypes import POINTER, Structure, byref, sizeof, windll
    from ctypes.wintypes import DWORD, HMONITOR, HWND, RECT

    class MonitorInfo(Structure):
        _fields_ = [("cbSize", DWORD), ("rcMonitor", RECT), ("rcWork", RECT), ("dwFlags", DWORD)]

    user32 = windll.user32
    user32.MonitorFromWindow.argtypes = [HWND, DWORD]
    user32.MonitorFromWindow.restype = HMONITOR
    user32.GetMonitorInfoW.argtypes = [HMONITOR, POINTER(MonitorInfo)]
    user32.GetWindowRect.argtypes = [HWND, POINTER(RECT)]
    user32.GetClientRect.argtypes = [HWND, POINTER(RECT)]

    # frame() is the decorated HWND. Query Win32 in the same DPI context as Tk.
    monitor = user32.MonitorFromWindow(int(anchor.frame(), 0), 2)  # MONITOR_DEFAULTTONEAREST
    info = MonitorInfo()
    info.cbSize = sizeof(info)
    if not monitor or not user32.GetMonitorInfoW(monitor, byref(info)):
        return None

    frame = int(window.frame(), 0)
    outer, client = RECT(), RECT()
    if not user32.GetWindowRect(frame, byref(outer)) or not user32.GetClientRect(frame, byref(client)):
        return None
    work = info.rcWork
    return _WorkArea(
        work.left, work.top, work.right - work.left, work.bottom - work.top,
        outer.right - outer.left - client.right,
        outer.bottom - outer.top - client.bottom,
    )


def _work_area(window: tk.Tk | tk.Toplevel, anchor: tk.Tk) -> _WorkArea:
    # Let Tk create the native frame and settle the requested widget size,
    # without displaying the withdrawn top-level.
    window.update_idletasks()
    if sys.platform == "win32":
        area = _windows_work_area(window, anchor)
        if area is not None:
            return area

    # Without work-area information leave room for decorations and desktop bars.
    return _WorkArea(32, 48, anchor.winfo_screenwidth() - 64, anchor.winfo_screenheight() - 96)


def size_main_window(window: tk.Tk) -> None:
    """Set the initial geometry of the withdrawn root after building its layout."""
    area = _work_area(window, window)
    min_width, min_height = area.fit(1000, 600)
    width = max(min_width, round(area.width * 0.85) - area.frame_width, window.winfo_reqwidth())
    height = max(min_height, round(area.height * 0.92) - area.frame_height, window.winfo_reqheight())
    window.minsize(min_width, min_height)
    window.geometry(area.centered_geometry(width, height))


def center_dialog(window: tk.Toplevel, parent: tk.Tk) -> None:
    """Center a withdrawn dialog on the parent's current display, not its bounds."""
    area = _work_area(window, parent)
    window.geometry(area.centered_geometry(window.winfo_reqwidth(), window.winfo_reqheight()))

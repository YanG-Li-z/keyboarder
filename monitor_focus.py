import psutil
import win32gui
import win32con
import time

import win32process


def get_process_name(hwnd):
    """
    获取窗口对应的进程名
    """
    try:
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        process = psutil.Process(pid)
        return process.name()
    except Exception as e:
        return "Unknown"
def monitor_window_focus():
    """
    实时监控窗口焦点变化
    """
    last_hwnd = None
    while True:
        try:
            # 获取当前焦点窗口
            hwnd = win32gui.GetForegroundWindow()
            # 如果窗口发生变化
            if hwnd != last_hwnd:
                window_title = win32gui.GetWindowText(hwnd)
                window_class = win32gui.GetClassName(hwnd)
                process_name = get_process_name(hwnd)
                last_hwnd = hwnd
                print(f"焦点切换到: {window_title} (类名: {window_class}) ,{process_name}")
                # return window_class
            time.sleep(0.5)
        except Exception as e:
            print(f"监控出错: {e}")

if __name__ == "__main__":
    # 启动监控
    monitor_window_focus()

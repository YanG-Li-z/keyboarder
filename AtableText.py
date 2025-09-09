import re
import threading
import time
import tkinter as tk
from tkinter import ttk
import psutil
import win32gui
import win32process

from keyboard_conf import keyboard_record
import keyboard as keyb


class AdjustableTextBox:
    def __init__(self):
        self.root = tk.Tk()
        # 设置窗口属性
        self.root.title("")
        self.root.geometry("250x500")
        self.root.attributes('-alpha', 0.9)  # 初始透明度
        # 创建控件变量
        self.alpha_var = tk.DoubleVar(value=0.9)
        self.setup_ui()

    def setup_ui(self):
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="1")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 文本框
        self.text_widget = tk.Text(main_frame, wrap=tk.WORD, width=40, height=15, font=('微软雅黑', 12),
                                   state=tk.DISABLED)
        self.text_widget.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 滚动条
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.text_widget.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.text_widget.configure(yscrollcommand=scrollbar.set)

        # 控制面板
        # 最佳缩小方案
        control_frame = ttk.Frame(main_frame, height=25)  # 固定小高度
        control_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        control_frame.grid_propagate(False)  # 防止自动调整大小

        # 紧凑的控件布局
        ttk.Label(control_frame, text="透明度:").grid(row=0, column=0, sticky=tk.W, padx=2, pady=0)

        alpha_scale = ttk.Scale(control_frame, from_=0.5, to=1.0, variable=self.alpha_var,
                                orient=tk.HORIZONTAL, command=self.change_alpha)
        alpha_scale.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        alpha_scale.bind('<Button-1>', self.on_scale_click)
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(0, weight=1)
        control_frame.columnconfigure(1, weight=1)

    def change_alpha(self, event):
        """调整透明度"""
        alpha = self.alpha_var.get()
        self.root.attributes('-alpha', alpha)

    def on_scale_click(self, event):
        """处理鼠标点击事件"""
        return "break"

    def text_write(self, text=None):
        """写入文本"""
        if text is None:
            text = keyboard_record.get("explorer.exe")
        self.text_widget.config(state=tk.NORMAL)
        self.text_widget.delete(1.0, tk.END)
        for k, v in text.items():
            self.text_widget.insert(tk.END, k + " : " + v + "\n")
        self.text_widget.config(state=tk.DISABLED)

    def update_text(self, keys=None):
        """更新文本"""
        self.text_widget.config(state=tk.NORMAL)
        content = self.text_widget.get("1.0", "end-1c")
        new_text = set()
        if keys:
            self.text_widget.delete("1.0", "end-1c")
            for line in content.split("\n"):
                if re.findall(re.escape(keys), line, re.IGNORECASE):
                    new_text.add(line)
                # else:
                #     self.text_widget.insert(tk.END, line + "\n")
        for n_text in new_text:
            self.text_widget.insert(tk.END, n_text + "\n")
        self.text_widget.config(state=tk.DISABLED)

    def focus_monitor(self):
        """监听窗口焦点"""
        last_hwnd = None
        while True:
            try:
                # 获取当前焦点窗口
                hwnd = win32gui.GetForegroundWindow()
                # 如果窗口发生变化
                if hwnd != last_hwnd:
                    _, pid = win32process.GetWindowThreadProcessId(hwnd)
                    process = psutil.Process(pid)
                    last_hwnd = hwnd
                    value = keyboard_record.get(process.name())
                    self.root.title(process.name())
                    if value:
                        self.text_write(value)
                    else:
                        self.text_write()
                time.sleep(0.2)
            except Exception as e:
                print(f"监控窗口出错: {e}")

    def keyb_monitor(self):
        keys = []
        key_state = set()
        combine_keys = lambda key_list: '+'.join(key_list)
        while True:
            try:
                event = keyb.read_event()
                if event.event_type == keyb.KEY_DOWN:
                    keys.append(event.name)
                    n_keys = list(set(keys))
                    n_keys.sort(key=keys.index)
                    if n_keys != key_state:
                        combind = combine_keys(n_keys)
                        self.update_text(combind)
                        key_state = n_keys.copy()
                        print(key_state)
                elif event.event_type == keyb.KEY_UP:
                    keys = []
                    if not keys:
                        # key_state = keys.copy()
                        value = keyboard_record.get(self.root.title())
                        self.text_write(value)

            except Exception as e:
                print(f"监控按键出错: {e}")

    def start_focus(self):
        monitor_thread = threading.Thread(target=self.focus_monitor)
        monitor_thread.daemon = True
        monitor_thread.start()

        keyb_thread = threading.Thread(target=self.keyb_monitor)
        keyb_thread.daemon = True
        keyb_thread.start()

    def run(self):
        self.root.mainloop()


# 运行应用
if __name__ == "__main__":
    app = AdjustableTextBox()
    app.start_focus()
    app.run()

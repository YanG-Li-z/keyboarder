import base64
import re
import threading
import time
import tkinter as tk
from io import BytesIO
from tkinter import ttk
import psutil
import win32gui
import win32process
from keyboard_conf import keyboard_record
import keyboard as keyb
from PIL import Image, ImageTk


class AdjustableTextBox:
    def __init__(self):
        self.root = tk.Tk()
        # 设置窗口属性
        self.title_flag = True
        self.pos_flag = True
        self.root.title("")
        self.root.geometry("300x500")
        self.root.attributes('-alpha', 0.9)  # 初始透明度
        self.set_base64_logo()
        self.search_var = tk.StringVar()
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

        # 控制面板框架
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        # 搜索区域 - 放在第一行
        ttk.Label(control_frame, text="搜索:").grid(row=0, column=0, sticky=tk.N, padx=2, pady=2)
        self.search_entry = ttk.Entry(control_frame, textvariable=self.search_var)
        self.search_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=2, pady=2)
        self.search_entry.bind('<FocusIn>', self.on_search_focus)
        self.search_entry.bind('<FocusOut>', self.off_search_focus)

        self.search_button = ttk.Button(control_frame, text="搜索", command=self.search_func)
        self.search_button.grid(row=0, column=2, sticky=(tk.W, tk.E), padx=2, pady=2)

        # # 透明度区域 - 放在第二行
        # ttk.Label(control_frame, text="透明度:").grid(row=1, column=0, sticky=(tk.W,tk.E),padx=2, pady=2)
        # alpha_scale = ttk.Scale(control_frame, from_=0.5, to=1.0, variable=self.alpha_var,
        #                         orient=tk.HORIZONTAL, command=self.change_alpha)
        # alpha_scale.grid(row=1, column=1, sticky=(tk.W,tk.E), padx=5, pady=2)
        # alpha_scale.bind('<Button-1>', self.on_scale_click)

        self.top_button = ttk.Button(control_frame, text="置顶", command=self.top_func)
        self.top_button.grid(row=1, column=0, sticky=(tk.W, tk.E), padx=2, pady=2)

        self.lock_button = ttk.Button(control_frame, text="锁定", command=self.lock_func)
        self.lock_button.grid(row=1, column=2, sticky=(tk.W, tk.E), padx=2, pady=2)
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(0, weight=1)
        control_frame.columnconfigure(0, weight=1)
        control_frame.columnconfigure(1, weight=1)
        control_frame.columnconfigure(2, weight=1)

    def set_base64_logo(self):
        base64_string = """
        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
        """
        base64_string = base64_string.strip().replace('\n', '').replace('\r', '').replace(' ', '')

        # 解码base64
        image_data = base64.b64decode(base64_string)

        # 创建内存中的图片
        image = Image.open(BytesIO(image_data))

        # 转换为tkinter PhotoImage
        photo = ImageTk.PhotoImage(image)

        # 设置图标
        self.root.iconphoto(True, photo)

        # 保存引用防止被垃圾回收
        self.root.icon_image = photo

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
            text = keyboard_record.get("explorer")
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

    def search_func(self):
        """搜索功能"""
        search_term = self.search_var.get()
        self.update_text(search_term)
        self.pos_flag = True

    def lock_func(self):
        """锁定功能"""
        self.title_flag = False
        self.lock_button.config(text="解锁", command=self.unlock_func)

    def unlock_func(self):
        """解锁功能"""
        self.title_flag = True
        self.lock_button.config(text="锁定", command=self.lock_func)

    def on_search_focus(self, event):
        """处理搜索框获取焦点事件"""
        self.search_entry.after(1, self.get_position)

    def get_position(self):
        cursor_pos = self.search_entry.index(tk.INSERT)
        if cursor_pos == 0:
            self.pos_flag = False

    def off_search_focus(self, event):
        """处理搜索框失去焦点事件"""
        self.pos_flag = True

    def top_func(self):
        """置顶功能"""
        self.root.attributes('-topmost', True)
        self.top_button.config(text="取消", command=self.cancel_top_func)

    def cancel_top_func(self):
        """取消置顶功能"""
        self.root.attributes('-topmost', False)
        self.top_button.config(text="置顶", command=self.top_func)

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
                    if pid <= 0:
                        continue
                    process = psutil.Process(pid)
                    if self.title_flag:
                        last_hwnd = hwnd
                        p_name = process.name().rsplit('.', 1)[0]
                        self.root.title(p_name)
                        value = keyboard_record.get(p_name)
                        if value:
                            self.text_write(value)
                        else:
                            self.text_write()
                time.sleep(0.2)
            except Exception as e:
                print(f"监控窗口出错: {e}")

    def keyb_monitor(self):
        keys = []
        key_state = ""
        combine_keys = lambda key_list: '+'.join(key_list)
        while True:
            try:
                if not self.pos_flag:
                    pass
                else:
                    event = keyb.read_event()
                    if event.event_type == keyb.KEY_DOWN:
                        keys.append(event.name)
                        n_keys = list(set(keys))
                        n_keys.sort(key=keys.index)
                        if n_keys != key_state:
                            combind = combine_keys(n_keys)
                            self.update_text(combind)
                            key_state = n_keys.copy()
                    elif event.event_type == keyb.KEY_UP:
                        keys = []
                        key_state = ""
                        # key_state.remove(event.name)
                        if not keys:
                            # key_state = keys.copy()
                            value = keyboard_record.get(self.root.title())
                            self.text_write(value)
                time.sleep(0.1)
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

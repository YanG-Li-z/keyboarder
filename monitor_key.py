import keyboard as keyb


def on_key_event(event):
    """监听键盘事件并打印键值"""



    if event.event_type == keyb.KEY_DOWN:  # 只处理按下事件
        # print(f"按键: {event.name}, 扫描码: {event.scan_code}, 键值: {event.name}")
        print(event.name,event.event_type)
def keyboard_monitor():
    """键盘监控"""
    keyb.hook(on_key_event)
    keyb.wait()

if __name__ == '__main__':
    keyboard_monitor()

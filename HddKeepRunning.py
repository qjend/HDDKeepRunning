import tkinter as tk
from tkinter import messagebox, filedialog, scrolledtext
import threading
import time
import os
from datetime import datetime

class HDDMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("硬盘防休眠")
        self.root.geometry("650x600")
        
        self.is_running = False
        self.target_paths = []

        # --- UI 布局 ---
        tk.Label(root, text="硬盘防休眠", font=("Microsoft YaHei", 16, "bold")).pack(pady=10)
        
        # 路径管理区
        path_frame = tk.Frame(root)
        path_frame.pack(pady=5, padx=20, fill=tk.X)
        tk.Button(path_frame, text="＋ 添加位置", command=self.add_path, width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(path_frame, text="－ 移除位置", command=self.remove_path, width=15).pack(side=tk.LEFT)
        
        self.listbox = tk.Listbox(root, height=5, font=("Consolas", 10), selectmode=tk.SINGLE)
        self.listbox.pack(pady=5, padx=20, fill=tk.X)

        # 参数设置区
        settings_frame = tk.Frame(root)
        settings_frame.pack(pady=10)
        tk.Label(settings_frame, text="写入频率 (秒):").pack(side=tk.LEFT)
        self.time_entry = tk.Entry(settings_frame, width=8)
        self.time_entry.insert(0, "30")
        self.time_entry.pack(side=tk.LEFT, padx=5)

        # 控制按钮
        self.btn_toggle = tk.Button(root, text="▶ 开始执行", width=35, height=2, 
                                   bg="#28a745", fg="white", font=("微软雅黑", 10, "bold"),
                                   command=self.toggle_process)
        self.btn_toggle.pack(pady=10)

        # 日志输出区
        log_label_frame = tk.Frame(root)
        log_label_frame.pack(fill=tk.X, padx=20)
        tk.Label(log_label_frame, text="实时日志:", font=("微软雅黑", 9)).pack(side=tk.LEFT)
        tk.Button(log_label_frame, text="清除日志", command=self.clear_log, font=("微软雅黑", 8)).pack(side=tk.RIGHT)

        self.log_area = scrolledtext.ScrolledText(root, height=15, font=("Consolas", 9), state='disabled', bg="#1e1e1e", fg="#dcdcdc")
        self.log_area.pack(pady=5, padx=20, fill=tk.BOTH, expand=True)

    def log(self, message, color=None):
        """带颜色的日志输出"""
        self.log_area.config(state='normal')
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_area.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_area.see(tk.END)
        self.log_area.config(state='disabled')

    def clear_log(self):
        self.log_area.config(state='normal')
        self.log_area.delete(1.0, tk.END)
        self.log_area.config(state='disabled')

    def add_path(self):
        path = filedialog.askdirectory()
        if path:
            path = os.path.abspath(path)
            if path not in self.target_paths:
                self.target_paths.append(path)
                self.listbox.insert(tk.END, path)
                self.log(f"已添加: {path}")

    def remove_path(self):
        selected = self.listbox.curselection()
        if selected:
            path = self.listbox.get(selected[0])
            self.target_paths.remove(path)
            self.listbox.delete(selected[0])
            self.log(f"已移除: {path}")

    def toggle_process(self):
        if not self.target_paths:
            messagebox.showwarning("请先添加位置")
            return

        if not self.is_running:
            try:
                self.interval = int(self.time_entry.get())
                if self.interval < 1: raise ValueError
            except ValueError:
                messagebox.showerror("错误")
                return

            self.is_running = True
            self.log("="*40)
            self.log("系统启动：正在保活以下盘符...")
            for p in self.target_paths: self.log(f" - {p}")
            self.log("="*40)
            
            self.btn_toggle.config(text="■ 停止执行", bg="#dc3545")
            self.time_entry.config(state='disabled')
            threading.Thread(target=self.keep_alive_loop, daemon=True).start()
        else:
            self.is_running = False
            self.log("保活已关闭")
            self.btn_toggle.config(text="▶ 开始执行", bg="#28a745")
            self.time_entry.config(state='normal')

    def keep_alive_loop(self):
        while self.is_running:
            for path in self.target_paths:
                if not self.is_running: break
                try:
                    # 确定文件名
                    file_path = os.path.join(path, "Keep running")
                    # 覆盖写入当前精确时间
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(f"Active at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                    
                    # 在日志中明确指出是哪个分区
                    drive_name = os.path.splitdrive(path)[0] 
                    display_name = drive_name if drive_name else path
                    self.log(f"成功保活 -> {display_name} ({path})")
                    
                except Exception as e:
                    self.log(f"保活失败 -> {path} | 原因: {str(e)}")
            
            self.log("-" * 30) # 分割线
            
            # 倒计时循环
            for _ in range(self.interval):
                if not self.is_running: break
                time.sleep(1)

if __name__ == "__main__":
    root = tk.Tk()
    # 启用高清模式
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    
    app = HDDMonitorApp(root)
    root.mainloop()
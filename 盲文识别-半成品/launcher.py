"""
中文盲文OCR系统 - GUI启动器
一键启动所有服务
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import threading
import time
import os
import sys
import webbrowser
from pathlib import Path

class BrailleOCRLauncher:
    """启动器主类"""

    def __init__(self, root):
        self.root = root
        self.root.title("中文盲文OCR识别系统 - 启动器")
        self.root.geometry("600x500")
        self.root.resizable(False, False)

        # 设置图标（如果存在）
        try:
            self.root.iconbitmap('icon.ico')
        except:
            pass

        # 状态变量
        self.backend_process = None
        self.is_running = False
        self.log_text = None

        # 创建UI
        self.create_ui()

        # 设置窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_ui(self):
        """创建用户界面"""
        # 标题
        title_frame = ttk.Frame(self.root)
        title_frame.pack(fill=tk.X, padx=20, pady=20)

        title_label = ttk.Label(
            title_frame,
            text="🔤 中文盲文OCR识别系统",
            font=("Arial", 16, "bold")
        )
        title_label.pack()

        subtitle_label = ttk.Label(
            title_frame,
            text="超脑AI & Inclusion X 融合加速器项目",
            font=("Arial", 10)
        )
        subtitle_label.pack()

        # 状态显示
        status_frame = ttk.LabelFrame(self.root, text="系统状态", padding=10)
        status_frame.pack(fill=tk.X, padx=20, pady=10)

        self.status_label = ttk.Label(
            status_frame,
            text="● 后端服务：未启动",
            font=("Arial", 10),
            foreground="red"
        )
        self.status_label.pack(anchor=tk.W)

        self.frontend_label = ttk.Label(
            status_frame,
            text="● 前端界面：就绪",
            font=("Arial", 10),
            foreground="green"
        )
        self.frontend_label.pack(anchor=tk.W)

        # 按钮区域
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill=tk.X, padx=20, pady=20)

        self.start_btn = ttk.Button(
            button_frame,
            text="🚀 启动系统",
            command=self.start_system,
            width=20
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = ttk.Button(
            button_frame,
            text="⏹️ 停止系统",
            command=self.stop_system,
            width=20,
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        self.open_btn = ttk.Button(
            button_frame,
            text="🌐 打开前端",
            command=self.open_frontend,
            width=20
        )
        self.open_btn.pack(side=tk.LEFT, padx=5)

        # 日志区域
        log_frame = ttk.LabelFrame(self.root, text="运行日志", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建文本框和滚动条
        scrollbar = ttk.Scrollbar(log_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.log_text = tk.Text(
            log_frame,
            height=10,
            width=70,
            yscrollcommand=scrollbar.set,
            font=("Courier", 9),
            bg="#f5f5f5"
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.log_text.yview)

        # 底部信息
        info_frame = ttk.Frame(self.root)
        info_frame.pack(fill=tk.X, padx=20, pady=10)

        info_label = ttk.Label(
            info_frame,
            text="💡 提示：启动后会自动打开前端界面。后端服务运行在 http://localhost:5000",
            font=("Arial", 9),
            foreground="blue"
        )
        info_label.pack(anchor=tk.W)

    def log(self, message):
        """添加日志"""
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_message)
        self.log_text.see(tk.END)
        self.root.update()

    def start_system(self):
        """启动系统"""
        if self.is_running:
            messagebox.showwarning("警告", "系统已在运行中")
            return

        self.log("=" * 60)
        self.log("正在启动中文盲文OCR系统...")
        self.log("=" * 60)

        # 在后台线程启动
        thread = threading.Thread(target=self._start_backend)
        thread.daemon = True
        thread.start()

    def _start_backend(self):
        """启动后端服务"""
        try:
            self.log("检查Python环境...")
            result = subprocess.run(
                [sys.executable, "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            self.log(f"✓ {result.stdout.strip()}")

            self.log("检查依赖...")
            result = subprocess.run(
                [sys.executable, "-m", "pip", "list"],
                capture_output=True,
                text=True,
                timeout=10
            )

            if "Flask" not in result.stdout:
                self.log("⚠ 检测到缺少依赖，正在安装...")
                self.log("这可能需要几分钟，请耐心等待...")
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
                    capture_output=True,
                    text=True,
                    timeout=300
                )
                if result.returncode == 0:
                    self.log("✓ 依赖安装成功")
                else:
                    self.log("✗ 依赖安装失败")
                    self.log(result.stderr)
                    return

            self.log("✓ 依赖检查完成")

            self.log("启动Flask后端服务...")
            self.log("服务地址：http://localhost:5000")

            # 启动Flask应用
            self.backend_process = subprocess.Popen(
                [sys.executable, "app.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )

            self.is_running = True
            self.update_ui_running()

            self.log("✓ 后端服务已启动")
            self.log("等待服务就绪...")

            # 等待服务就绪
            time.sleep(3)

            # 检查服务是否正常
            try:
                import urllib.request
                response = urllib.request.urlopen("http://localhost:5000/api/health", timeout=5)
                if response.status == 200:
                    self.log("✓ 后端服务运行正常")
                    self.log("")
                    self.log("🎉 系统启动成功！")
                    self.log("正在打开前端界面...")
                    self.root.after(1000, self.open_frontend)
            except Exception as e:
                self.log(f"⚠ 服务检查失败: {e}")

        except Exception as e:
            self.log(f"✗ 启动失败: {e}")
            self.is_running = False
            self.update_ui_stopped()

    def stop_system(self):
        """停止系统"""
        if not self.is_running:
            messagebox.showwarning("警告", "系统未运行")
            return

        self.log("正在停止系统...")

        if self.backend_process:
            self.backend_process.terminate()
            try:
                self.backend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.backend_process.kill()

        self.is_running = False
        self.update_ui_stopped()
        self.log("✓ 系统已停止")

    def open_frontend(self):
        """打开前端界面"""
        try:
            # 获取HTML文件路径
            html_file = Path(__file__).parent / "braille_ocr_full.html"

            if not html_file.exists():
                messagebox.showerror("错误", f"找不到前端文件：{html_file}")
                return

            # 打开浏览器
            webbrowser.open(f"file:///{html_file.absolute()}")
            self.log("✓ 前端界面已打开")

        except Exception as e:
            messagebox.showerror("错误", f"打开前端失败：{e}")
            self.log(f"✗ 打开前端失败: {e}")

    def update_ui_running(self):
        """更新UI为运行状态"""
        self.status_label.config(text="● 后端服务：运行中", foreground="green")
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)

    def update_ui_stopped(self):
        """更新UI为停止状态"""
        self.status_label.config(text="● 后端服务：未启动", foreground="red")
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)

    def on_closing(self):
        """窗口关闭事件"""
        if self.is_running:
            if messagebox.askyesno("确认", "系统正在运行，确定要退出吗？"):
                self.stop_system()
                self.root.destroy()
        else:
            self.root.destroy()

def main():
    """主函数"""
    root = tk.Tk()
    app = BrailleOCRLauncher(root)
    root.mainloop()

if __name__ == "__main__":
    main()

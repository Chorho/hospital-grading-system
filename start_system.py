#!/usr/bin/env python3
"""
最终修复启动脚本 - 直接使用npm命令
"""

import os
import sys
import time
import subprocess
import webbrowser
import threading
from pathlib import Path

class FixedStarter:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.backend_dir = self.project_root / "backend"
        self.frontend_dir = self.project_root / "frontend"
        
        self.backend_port = 2024
        self.frontend_port = 827
        self.processes = []
        
    def start_backend(self):
        """启动后端服务"""
        print("🚀 启动后端服务...")
        
        try:
            process = subprocess.Popen(
                [sys.executable, "run.py"],
                cwd=self.backend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            self.processes.append(("backend", process))
            
            def read_output():
                while True:
                    line = process.stdout.readline()
                    if line:
                        print(f"[后端] {line.strip()}")
                    if process.poll() is not None:
                        break
            
            threading.Thread(target=read_output, daemon=True).start()
            
            print("等待后端启动...")
            time.sleep(8)
            return True
            
        except Exception as e:
            print(f"❌ 后端启动失败: {e}")
            return False
    
    def start_frontend_simple(self):
        """简单方式启动前端 - 直接使用shell命令"""
        print("🎨 启动前端服务...")
        
        try:
            # 方法1: 使用shell=True让系统自己找npm
            if os.name == 'nt':  # Windows
                process = subprocess.Popen(
                    "npm run serve",
                    cwd=self.frontend_dir,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    bufsize=1,
                    universal_newlines=True
                )
            else:  # Linux/Mac
                process = subprocess.Popen(
                    "npm run serve",
                    cwd=self.frontend_dir,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    bufsize=1,
                    universal_newlines=True
                )
            
            self.processes.append(("frontend", process))
            
            def read_output():
                frontend_started = False
                while True:
                    line = process.stdout.readline()
                    if line:
                        line_stripped = line.strip()
                        print(f"[前端] {line_stripped}")
                        
                        # 检测前端启动成功
                        if "Local:" in line_stripped and not frontend_started:
                            print("✅ 前端服务启动成功！")
                            frontend_started = True
                            # 通知主线程前端已启动
                            self.frontend_ready = True
                    
                    if process.poll() is not None:
                        print("[前端] 进程已退出")
                        break
            
            threading.Thread(target=read_output, daemon=True).start()
            
            # 等待前端启动
            print("等待前端编译...")
            self.frontend_ready = False
            for i in range(60):  # 最多等待60秒
                if self.frontend_ready:
                    return True
                if process.poll() is not None:
                    print("❌ 前端进程已退出")
                    return False
                time.sleep(1)
            
            print("⚠️  前端启动较慢，但进程仍在运行")
            return True
            
        except Exception as e:
            print(f"❌ 前端启动失败: {e}")
            return False
    
    def open_browser(self):
        """打开浏览器"""
        print("等待服务启动完成...")
        time.sleep(15)  # 给前端更多时间编译
        
        print(f"\n🌐 打开浏览器...")
        
        # 打开前端
        frontend_url = f"http://localhost:{self.frontend_port}"
        print(f"📍 打开前端: {frontend_url}")
        webbrowser.open(frontend_url)
        
        # 打开后端文档
        backend_url = f"http://localhost:{self.backend_port}/docs"
        print(f"📚 打开API文档: {backend_url}")
        webbrowser.open(backend_url)
    
    def run(self):
        """运行启动流程"""
        try:
            print("🏥 医院等级评审考核系统")
            print("=" * 50)
            
            # 启动后端
            backend_ok = self.start_backend()
            if not backend_ok:
                print("❌ 后端启动失败")
                return
            
            time.sleep(3)
            
            # 启动前端
            frontend_ok = self.start_frontend_simple()
            
            print(f"""
            📊 启动状态:
            后端服务: ✅ 运行中 (端口 {self.backend_port})
            前端服务: {'✅ 运行中' if frontend_ok else '⚠️ 启动中...'} (端口 {self.frontend_port})
            """)
            
            # 延迟打开浏览器
            threading.Thread(target=self.open_browser, daemon=True).start()
            
            print(f"""
            🎉 系统启动中！
            
            请稍等片刻访问:
            前端系统: http://localhost:{self.frontend_port}
            后端API:  http://localhost:{self.backend_port}
            API文档: http://localhost:{self.backend_port}/docs
            
            👥 测试账号:
            管理员: admin / admin123
            普通用户: user1 / user123
            
            ⏳ 按 Ctrl+C 停止所有服务
            """)
            
            # 主循环
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n👋 停止服务...")
                
        except Exception as e:
            print(f"❌ 启动错误: {e}")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """清理进程"""
        print("\n🛑 停止所有服务...")
        for name, process in self.processes:
            try:
                if process.poll() is None:
                    print(f"停止 {name} 服务...")
                    process.terminate()
            except:
                pass
        time.sleep(2)
        print("✅ 清理完成")

if __name__ == "__main__":
    starter = FixedStarter()
    starter.run()
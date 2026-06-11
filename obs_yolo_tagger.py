"""
OBS YOLO 人物检测脚本
====================
启动 OBS 虚拟摄像头，让 yolo_detector.py 从中取帧进行检测。
"""

import obspython as obs
import os
import subprocess
import sys
import threading
import time

DETECTOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "yolo_detector.py")
proc = None
started = False


def script_description():
    return (
        "YOLO 人物检测 v3.0\n"
        "━━━━━━━━━━━━━━━\n"
        "启动 OBS 虚拟摄像头 → 启动检测进程 →\n"
        "检测画面在独立窗口中显示。\n\n"
        "使用步骤：\n"
        "1. 添加此脚本\n"
        "2. OBS 自动启动虚拟摄像头和检测窗口\n"
        "3. 在场景中添加「窗口采集」→ 选 YOLO 窗口\n\n"
        "注意：虚拟摄像头场景不要包含窗口采集，避免回环"
    )


def start_detector():
    global proc, started
    if started:
        return
    started = True

    # 找 Python
    pys = [
        "C:\\Users\\baichaoxi\\AppData\\Local\\Programs\\Python\\Python311\\python.exe",
        "D:\\python3.14\\python.exe",
    ]
    py = None
    for p in pys:
        if os.path.exists(p):
            py = p
            break
    if not py:
        print("[YOLO] 找不到 Python")
        return

    # 启动虚拟摄像头
    try:
        obs.obs_frontend_start_virtualcam()
        print("[YOLO] 虚拟摄像头已启动")
    except:
        print("[YOLO] 启动虚拟摄像头失败，请手动启动")

    # 启动检测进程
    try:
        proc = subprocess.Popen([py, DETECTOR], creationflags=subprocess.CREATE_NO_WINDOW)
        print(f"[YOLO] 检测进程已启动")
    except Exception as e:
        print(f"[YOLO] 启动失败: {e}")


def stop_detector():
    global proc, started
    started = False
    if proc and proc.poll() is None:
        proc.terminate()
        proc = None
    try:
        obs.obs_frontend_stop_virtualcam()
    except:
        pass
    print("[YOLO] 已停止")


def script_load(settings):
    print("[YOLO] 脚本加载中...")
    # 延迟启动，等 OBS 完全加载
    threading.Thread(target=lambda: (time.sleep(2), start_detector()), daemon=True).start()


def script_unload():
    stop_detector()

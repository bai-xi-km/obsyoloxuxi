@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 启动 YOLO 人物检测...
echo 请确保 OBS 虚拟摄像头已启动
echo.
C:\Users\baichaoxi\AppData\Local\Programs\Python\Python311\python.exe yolo_detector.py
pause

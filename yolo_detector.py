"""
YOLO 人物检测 - OBS 虚拟摄像头版
================================
读取 OBS 虚拟摄像头 → YOLO 检测 → 窗口显示
OBS 用窗口采集捕获此窗口即可。
"""

import cv2
import numpy as np
from ultralytics import YOLO
import os
import threading
import time
import sys

# ── 路径 ──
BASE = os.path.dirname(os.path.abspath(__file__))
MODELS = [
    os.path.join(BASE, "models", "yolov8n.pt"),          # COCO 80类（含 person）
    os.path.join(BASE, "models", "yolov8n_custom.pt"),   # 自定义（仅 Players）
]

# ── 配置 ──
CONF = 0.08              # 置信度阈值（越低检测越多，但可能误报）
INTERVAL = 3

# ── 状态 ──
model = None
names = []
dets = []
dlock = threading.Lock()
fcnt = 0
fps = 0
fpsc = 0
fpst = time.time()
WIN = "YOLO 人物检测"


def load():
    global model, names
    for p in MODELS:
        if os.path.exists(p):
            model = YOLO(p)
            names = list(model.names.values())
            sz = os.path.getsize(p) / 1048576
            print(f"[OK] {os.path.basename(p)} ({sz:.1f}MB)")
            print(f"[模型] 类别数: {len(names)}")
            print(f"[模型] 类别: {names}")
            # 检查是否有 person 类
            if 'person' in names:
                pid = names.index('person')
                print(f"[模型] 'person' 类别 ID = {pid}")
            else:
                print(f"[模型] 警告: 没有 'person' 类别!")
            return True
    print("[错误] 未找到模型文件")
    return False


def detect(rgb):
    global dets
    if model is None:
        return
    try:
        r = model(rgb, conf=CONF, iou=0.5, verbose=False)
        tmp = []
        for res in r:
            if res.boxes is None:
                continue
            for b in res.boxes:
                x1, y1, x2, y2 = map(int, b.xyxy[0])
                conf = float(b.conf[0])
                cid = int(b.cls[0])
                label = names[cid] if cid < len(names) else f"c{cid}"
                if label != 'person':
                    continue  # 只显示人物
                # 从全身框估算脸部区域 → 强制正方形
                pw = x2 - x1
                ph = y2 - y1
                hx1 = x1 + int(pw * 0.15)
                hy1 = y1 + int(ph * 0.04)
                hx2 = x2 - int(pw * 0.15)
                hy2 = y1 + int(ph * 0.34)
                # 转成正方形
                cx = (hx1 + hx2) // 2
                cy = (hy1 + hy2) // 2
                side = max(hx2 - hx1, hy2 - hy1)
                hx1 = cx - side // 2
                hx2 = cx + side // 2
                hy1 = cy - side // 2
                hy2 = cy + side // 2
                tmp.append(((hx1, hy1, hx2, hy2), conf, "head"))
        with dlock:
            dets[:] = tmp
    except Exception as e:
        print(f"[E] detect出错: {e}")


def draw(frame):
    global fps, fpsc, fpst
    with dlock:
        dd = list(dets)
    for (x1, y1, x2, y2), conf, label in dd:
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, f"{label} {conf:.2f}", (x1 + 2, y1 - 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)
    fpsc += 1
    if time.time() - fpst >= 1:
        fps = fpsc; fpsc = 0; fpst = time.time()
    status = f"{fps} FPS | {len(dd)} 人"
    if len(dd) > 0:
        status += f" | {dd[0][2]}"
    else:
        status += " | 未检测到"
    cv2.putText(frame, status, (12, 32),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 0), 2)
    return frame


def find_obs_camera():
    """搜索 OBS 虚拟摄像头设备"""
    for i in range(10):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            name = f"Camera #{i}"
            try:
                name += " " + cap.getBackendName()
            except:
                pass
            cap.release()
            # OBS 虚拟摄像头通常在索引 1-3
            print(f"  [{i}] {name}")
    print("尝试自动搜索 OBS 虚拟摄像头...")
    for i in range(10):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            # 尝试读取一帧确认是否 OBS
            ret, _ = cap.read()
            cap.release()
            if ret:
                print(f"  索引 {i}: 可用")
    return None


def main():
    global fcnt, fps, fpsc, fpst, dets

    if not load():
        input("按 Enter 退出...")
        return

    print("[信息] 正在搜索 OBS 虚拟摄像头...")

    cap = None
    # 优先尝试常见索引: 2 (OBS虚拟摄像头), 0 (物理摄像头)
    for idx in [2, 0, 1, 3, 4]:
        c = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
        if c.isOpened():
            # 尝试设置为高清分辨率来区分物理摄像头和虚拟摄像头
            c.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            c.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            ret, frame = c.read()
            if ret and frame is not None and frame.size > 0:
                h, w = frame.shape[:2]
                print(f"[OK] 摄像头索引 {idx}: {w}x{h}")
                cap = c
                break
            c.release()

    if cap is None:
        print("[错误] 找不到 OBS 虚拟摄像头")
        print("请确保: OBS → 工具 → 虚拟摄像头 → 启动")
        input("按 Enter 退出...")
        return

    cv2.namedWindow(WIN, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WIN, 960, 640)
    print("[信息] 按 ESC 退出")
    print("[提示] OBS → 添加「窗口采集」→ 选择此窗口")

    while True:
        ret, frame = cap.read()
        if not ret or frame is None:
            cv2.waitKey(10)
            continue

        fcnt += 1

        if fcnt % INTERVAL == 0:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            t = threading.Thread(target=detect, args=(rgb,), daemon=True)
            t.start()

        frame = draw(frame)
        cv2.imshow(WIN, frame)
        if cv2.waitKey(1) == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
    print("[信息] 已退出")


if __name__ == "__main__":
    main()

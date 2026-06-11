# OBS YOLO 头部检测

OBS 虚拟摄像头 → YOLOv8 人物检测 → 自动截取头部区域 → 窗口显示

## 项目结构

```
obsyolo/
├── yolo_detector.py       # 核心检测程序
├── start_yolo.bat         # Windows 一键启动脚本
├── obs_yolo_tagger.py     # OBS 脚本（启动虚拟摄像头 + 检测）
├── gen_diagrams.py        # 架构图生成脚本
├── architecture.png       # 架构总览图
├── dataflow.png           # 数据流图
├── algorithm.png          # 头部框算法图
├── README.md              # 项目说明
└── models/
    └── yolov8n.pt         # YOLOv8 nano COCO 模型（~6MB）
```

## 技术栈

| 技术 | 用途 |
|------|------|
| Python 3.11 | 主运行环境 |
| YOLOv8 (Ultralytics) | 人物目标检测 |
| OpenCV (cv2) | 摄像头读取、图像处理、窗口显示 |
| OBS Studio | 屏幕/窗口/游戏画面采集 |
| OBS Virtual Camera | 将 OBS 画面输出为虚拟摄像头 |

## 架构设计

![架构总览](architecture.png)

### 数据流

![数据流图](dataflow.png)

### 执行流程

![算法图示](algorithm.png)

## 使用方法

### 前置条件

- OBS Studio 已安装
- OBS Virtual Camera 插件已安装（OBS 28+ 自带）

### 步骤

1. **在 OBS 中设置场景** — 添加显示器捕获/游戏源/窗口捕获
2. **启动虚拟摄像头** — OBS → 工具 → 虚拟摄像头 → 启动
3. **运行检测程序**:
   - 双击 `start_yolo.bat`
   - 或在 OBS 中加载 `obs_yolo_tagger.py`（自动启动虚拟摄像头）
4. **OBS 捕获检测窗口** — 在 OBS 中添加「窗口采集」→ 选择 "YOLO 人物检测"
5. **按 ESC 退出**

### Python 依赖

```bash
pip install ultralytics opencv-python numpy
```

## 配置

在 `yolo_detector.py` 顶部调整：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `CONF` | 0.08 | 检测置信度阈值（越低越敏感） |
| `INTERVAL` | 3 | 每隔 N 帧检测一次 |

## 头部框算法

检测到人物后，根据人体框坐标估算头部区域：
- 水平收缩 15%（去除肩膀）
- 垂直范围 4%~34% （避开头顶，覆盖脸部到下巴）
- 强制转为正方形

## 参考

- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics)
- [OBS Studio](https://obsproject.com/)
